## Motivation

Hi, I am Eren and I want to improve my knowledge about MLOps so I start this repo at Dec 31 10:52 (+03:00). I hate categorical features yet this dataset only contains categorical features. I found it randomly though.


## What project does

The project's purpose is simple. Classification for nursery schools dataset of UCI machine learning repository one section later we will discuss about dataset also.

## Dataset

[You can click and go to dataset](https://archive.ics.uci.edu/dataset/76/nursery)
There is 8 features (categorical all) and 1 target. The problem is ranking applications for nursery schools. However this problem accepted by parting 3 subproblem such as: 
- .EMPLOY                   Explaination: Employment of parents and child's nursery
- .STRUCT_FINAN             Explaination: Family structure and financial standings.
- .SOC_HEALTH               Explaination: Social and health picture of the family

This table show us 3 subproblems and 3 subproblems part apart cumulatively 8 features shown as:

- .EMPLOY
    - ..parents             Explaination: Parents' occupation
    - ..has_nurs            Explaination: Child's nursery
- .STRUCT_FINAN    
    - ..STRUCT              Explaination: Family Structure
        - ...form           Explaination: Form of the family
        - ...children       Explaination: Number of children
    - ..housing             Explaination: Housing condition
    - ..finance             Explaination: Financial standing of the family
- .SOC_HEALTH
    - ..social              Explaination: Social condition
    - ..health              Explaination: Health condition

As you may understand ..name_of_feature and ...name_of_feature are features

## Tools and library used 

- Python 3.12.10 
- uvicorn
- fastapi
- xgboost

## How tosetup and run

git clone https://ErenEroglu61/nursery-mlops

python3 main.py 
go 0.0.0.0:8000
fill the form and predict

## Strugle I have been pass through
I can not able to do website even thought well-structed html i suck at css but js a little th machine learning part was easy maybe a liite confused about saving model

## What I Learned
Give frontend to AI

## Forward?
Not planning on to continue this repo but probably some MLOps stuff i will

