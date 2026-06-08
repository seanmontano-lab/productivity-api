from felco_api.core.config import create_app
from felco_api.core.firebase import cred  # Initialize Firebase
from felco_api.routers import (
    auth_router,
    activity_router,
    dashboard_router,
    import_router,
    export_router
)

app = create_app()

# Include routers
app.include_router(auth_router.router)
app.include_router(activity_router.router)
app.include_router(dashboard_router.router)
app.include_router(import_router.router)
app.include_router(export_router.router)


@app.get("/")
def root():
    return {"status": "FELCO API running ✅"}
