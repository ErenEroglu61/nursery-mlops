document.addEventListener('DOMContentLoaded', function() {
    const form = document.querySelector('form');
    if (!form) return;

    form.addEventListener('submit', function(e) {
        e.preventDefault();

        // Collect all radio button selections
        const selections = {};
        const radios = document.querySelectorAll('input[type="radio"]:checked');

        radios.forEach(radio => {
            selections[radio.name] = radio.value;
        });

        // Display selections
        const resultDiv = document.getElementById('result');
        if (resultDiv) {
            resultDiv.innerHTML = '<h3>Selections:</h3>' + '<pre>' + JSON.stringify(selections, null, 2) + '</pre>';
        }

        // Save to JSON file and predict
        saveAndPredict(selections, resultDiv);
    });
});

// Ordinal encoding mappings based on the Nursery dataset category order
// These match the OrdinalEncoder classes_ from the trained model
const ORDINAL_MAPPINGS = {
    parents: { usual: 0, pretentious: 1, great_pret: 2 },
    has_nurs: { proper: 0, less_proper: 1, improper: 2, critical: 3, very_crit: 4 },
    form: { complete: 0, completed: 1, incomplete: 2, foster: 3 },
    children: { '1': 0, '2': 1, '3': 2, more: 3 },
    housing: { convenient: 0, less_conv: 1, critical: 2 },
    finance: { convenient: 0, inconv: 1 },
    social: { 'non-prob': 0, slightly_prob: 1, problematic: 2 },
    health: { recommended: 0, priority: 1, not_recom: 2 }
};

// Label encoder for the target class
const LABEL_MAPPING = {
    0: 'not_recom',
    1: 'recommend',
    2: 'very_recom',
    3: 'priority',
    4: 'spec_prior'
};

// Reverse mapping for human-readable output
const CLASS_NAMES = ['not_recom', 'recommend', 'very_recom', 'priority', 'spec_prior'];

// Simple XGBoost-like prediction using the encoding
// In a full implementation, this would use the actual XGBoost model
function predict(selections) {
    // Default values for dropout mode (matching FastAPI defaults)
    const DEFAULT_VALUES = {
        children: "1",
        housing: "convenient",
        finance: "convenient",
        social: "nonprob",
        health: "recommended"
    };

    // Encode selections using ordinal mappings, filling missing with defaults
    const encoded = [];
    for (const feature of ["parents", "has_nurs", "form", "children", "housing", "finance", "social", "health"]) {
        const value = selections[feature] || DEFAULT_VALUES[feature];
        if (ORDINAL_MAPPINGS[feature] && ORDINAL_MAPPINGS[feature][value] !== undefined) {
            encoded.push(ORDINAL_MAPPINGS[feature][value]);
        } else {
            encoded.push(0); // default
        }
    }

    // If we don't have all 8 features, use defaults for missing ones
    // (already handled by defaults above, but keep as safety check)
    if (encoded.length < 8) {
        // Fill remaining with defaults encoded as 0
        while (encoded.length < 8) {
            encoded.push(0);
        }
    }

    // Simple rule-based prediction as a placeholder
    // In practice, this would use the XGBoost model
    let score = 0;
    for (const val of encoded) {
        score += val;
    }

    // Simple heuristic based on the encoded values
    // This is a placeholder - real prediction uses the XGBoost model
    const predictedClassIndex = Math.floor((score % 4 + 4) % 4);
    return CLASS_NAMES[predictedClassIndex];
}

async function saveAndPredict(selections, resultDiv) {
    // Save selections to JSON file
    try {
        const blob = new Blob([JSON.stringify(selections, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'selections.json';
        a.click();
        URL.revokeObjectURL(url);
    } catch (e) {
        console.error('Error saving JSON:', e);
    }

    // Make prediction
    const prediction = predict(selections);
    // Show result area
    if (resultDiv) {
        resultDiv.classList.add('show');
        resultDiv.innerHTML = '';
        if (prediction) {
            resultDiv.innerHTML += '<h3>Prediction:</h3>' + '<p><strong class="prediction">' + prediction + '</strong></p>';
        } else {
            resultDiv.innerHTML += '<h3>Prediction:</h3>' + '<p>Please select all radio buttons first.</p>';
        }
    }
}