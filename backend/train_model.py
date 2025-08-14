# # backend/app.py
# from fastapi import FastAPI
# from pydantic import BaseModel, Field
# import joblib
# import os
# from fastapi.middleware.cors import CORSMiddleware

# MODEL_PATH = os.path.join("models", "branch_model.pkl")
# model = joblib.load(MODEL_PATH)

# app = FastAPI(title="Branch Recommendation API")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=[
#         "http://localhost:5173",
#         "http://127.0.0.1:5173",
#         "http://localhost:3000",
#         "http://127.0.0.1:3000"
#     ],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )


# # Request schema
# class PredictRequest(BaseModel):
#     gender: str = Field(..., alias="Gender")
#     category: str = Field(..., alias="Category")
#     cet_percentile: float = Field(..., alias="CET_percentile")
#     jee_percentile: float = Field(..., alias="JEE_percentile")

# # Tier → branch mapping (same rules you defined)
# TIER_TO_BRANCHES = {
#     "High": ["Computer Science", "Information Technology", "AIDS"],
#     "Mid": ["EXTC", "Mechatronics"],
#     "Low": ["Civil", "Mechanical", "Electronics", "Design"]
# }

# @app.post("/predict")
# def predict(req: PredictRequest):
#     # Compute preferred score
#     preferred = max(req.cet_percentile, req.jee_percentile)

#     # Prepare a single-row dataframe for model input
#     import pandas as pd
#     X = pd.DataFrame([{
#         "Preferred_Score": preferred,
#         "Gender": req.gender,
#         "Category": req.category
#     }])

#     # predict
#     pred_tier = model.predict(X)[0]
#     proba = None
#     try:
#         proba = model.predict_proba(X).tolist()[0]
#     except Exception:
#         proba = None

#     recommended_branches = TIER_TO_BRANCHES.get(pred_tier, [])

#     return {
#         "tier": pred_tier,
#         "recommended_branches": recommended_branches,
#         "preferred_score": preferred,
#         "probabilities": proba
#     }
