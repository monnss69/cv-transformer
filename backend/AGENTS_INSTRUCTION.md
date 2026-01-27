# API Route Creation Procedure

When creating an API route, follow this model workflow:

1. Create the request model (if needed).
2. Create the response model (if needed).
3. Place models in the correct file under `backend/src/models/` (for example, `backend/src/models/resume.py`) and keep the comment headers consistent with existing sections
4. For PATCH request:
   The model will need to support creating a jsonpatch then used it to execute partial updates in Azure Cosmos DB (take `backend/src/models/resume.py` for example)

## Resume Routes Example (backend/src/routes/resume.py)

- GET `/resume`: Use `list_resumes` in `backend/src/dataaccess/resume.py` and return a list of `ResumeListResponse`.
- GET `/resume/{resume_id}`: Use `get_resume` in `backend/src/dataaccess/resume.py`; return `ResumeResponse` or 404 if not found.
- PATCH `/resume/{resume_id}`: Use `ResumePatchRequest` + `ResumeModel.generate_patch_diff`, then `patch_resume` in `backend/src/dataaccess/resume.py`; return no body on success (204) and no body on not found (404).
- DELETE `/resume/{resume_id}`: Use `delete_resume` in `backend/src/dataaccess/resume.py`; return no body on success (204) and no body on not found (404).
- General rules: All DB access lives in `backend/src/dataaccess/`, dependencies in `backend/src/utils/dependencies.py`, and use async where possible. Request/response models must be defined in `backend/src/models/`.
