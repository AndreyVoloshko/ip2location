from ip2location_service.interfaces.fastapi_app import create_app
from mangum import Mangum

app = create_app()
handler = Mangum(app)
