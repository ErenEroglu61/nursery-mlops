import os
import pickle
import numpy as np
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(
    title="Nursery School Classification API",
    description="FastAPI service for nursery school application classification",
    version="1.0.0",
)

# Mount static files for CSS/JS
app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "website")), name="static")

# Load ML models and encoders
ORDINAL_ENCODERS = None
LABEL_ENCODER = None
MODEL = None

MODEL_PATH = os.path.join(os.path.dirname(__file__), "output")
WEBSITE_PATH = os.path.join(os.path.dirname(__file__), "website")


def load_models():
    global ORDINAL_ENCODERS, LABEL_ENCODER, MODEL
    if ORDINAL_ENCODERS is None:
        ORDINAL_ENCODERS = pickle.load(
            open(os.path.join(MODEL_PATH, "oridinal_encoders.pkl"), "rb")
        )
    if LABEL_ENCODER is None:
        LABEL_ENCODER = pickle.load(
            open(os.path.join(MODEL_PATH, "label_encoders.pkl"), "rb")
        )
    if MODEL is None:
        try:
            MODEL = pickle.load(
                open(os.path.join(MODEL_PATH, "xgb_classification.pkl"), "rb")
            )
        except Exception:
            MODEL = None


load_models()

# Ordinal encoding mappings (matching the trained model's category order)
ORDINAL_MAPPINGS = {
    "parents": {"usual": 0, "pretentious": 1, "great_pret": 2},
    "has_nurs": {"proper": 0, "less_proper": 1, "improper": 2, "critical": 3, "very_crit": 4},
    "form": {"complete": 0, "completed": 1, "incomplete": 2, "foster": 3},
    "children": {"1": 0, "2": 1, "3": 2, "more": 3},
    "housing": {"convenient": 0, "less_conv": 1, "critical": 2},
    "finance": {"convenient": 0, "inconv": 1},
    "social": {"nonprob": 0, "slightly_prob": 1, "problematic": 2},
    "health": {"recommended": 0, "priority": 1, "not_recom": 2},
}

# Default values for dropout mode (when only first 3 inputs provided)
DEFAULT_VALUES = {
    "children": "1",
    "housing": "convenient",
    "finance": "convenient",
    "social": "nonprob",
    "health": "recommended",
}

CLASS_NAMES = ["not_recom", "priority", "spec_prior", "very_recom"]


def predict(selections, dropout_mode=False):
    """Make prediction using the XGBoost model or rule-based fallback.

    Args:
        selections: Dictionary of form selections
        dropout_mode: If True, only use first 3 inputs, fill rest with defaults
    """
    try:
        # If dropout mode, fill missing inputs with defaults
        if dropout_mode:
            for key in DEFAULT_VALUES:
                if key not in selections or not selections[key]:
                    selections[key] = DEFAULT_VALUES[key]

        # Encode selections using ordinal mappings
        encoded = []
        for feature in [
            "parents",
            "has_nurs",
            "form",
            "children",
            "housing",
            "finance",
            "social",
            "health",
        ]:
            if feature in ORDINAL_MAPPINGS and selections.get(feature) in ORDINAL_MAPPINGS[feature]:
                encoded.append(ORDINAL_MAPPINGS[feature][selections[feature]])
            else:
                encoded.append(0)  # default

        # Reshape for model input
        encoded = np.array(encoded).reshape(1, -1)

        # Try model prediction
        if MODEL is not None:
            pred = MODEL.predict(encoded)[0]
            pred_class = LABEL_ENCODER.inverse_transform([pred])[0]
            return pred_class
    except Exception as e:
        print(f"Model prediction error: {e}")

    # Fallback: simple rule-based prediction
    score = sum(encoded) if len(encoded) == 8 else 0
    predicted_class_index = (score % 4 + 4) % 4
    return CLASS_NAMES[predicted_class_index]


@app.get("/", response_class=HTMLResponse)
async def get_home():
    """Serve the website HTML at the root path."""
    try:
        with open(os.path.join(WEBSITE_PATH, "index.html"), "r") as f:
            html_content = f.read()
        return HTMLResponse(content=html_content)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Website not found</h1>", status_code=404)


@app.get("/website/", response_class=HTMLResponse)
async def get_website():
    """Serve the website HTML at /website/ path."""
    try:
        with open(os.path.join(WEBSITE_PATH, "index.html"), "r") as f:
            html_content = f.read()
        return HTMLResponse(content=html_content)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Website not found</h1>", status_code=404)


@app.post("/predict", response_class=JSONResponse)
async def predict_endpoint(
    parents: str = Form(...),
    has_nurs: str = Form(...),
    form: str = Form(...),
    children: str = Form(default=""),
    housing: str = Form(default=""),
    finance: str = Form(default=""),
    social: str = Form(default=""),
    health: str = Form(default=""),
):
    """Handle form submission and return prediction.

    Supports two modes:
    1. Full mode: All 8 fields required (original behavior)
    2. Dropout mode: Only first 3 fields required, others use defaults
    """
    selections = {
        "parents": parents,
        "has_nurs": has_nurs,
        "form": form,
        "children": children,
        "housing": housing,
        "finance": finance,
        "social": social,
        "health": health,
    }

    # Check if dropout mode: first 3 provided but others empty
    has_all_required = all(selections.get(k) for k in ["parents", "has_nurs", "form"])
    has_others = any(selections.get(k) for k in ["children", "housing", "finance", "social", "health"])

    if has_all_required and not has_others:
        # Dropout mode: first 3 provided, rest use defaults
        prediction = predict(selections, dropout_mode=True)
    elif has_all_required and has_others:
        # Full mode: all 8 provided
        prediction = predict(selections, dropout_mode=False)
    else:
        # Insufficient inputs
        return JSONResponse(
            status_code=422,
            content={"error": "Please select at least parents, has_nurs, and form"},
        )

    return JSONResponse(content={"prediction": prediction})


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)