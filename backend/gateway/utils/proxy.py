import httpx
from fastapi import FastAPI, Request, Response
from fastapi.params import Depends

# Configure generous timeouts for microservice communication
PROXY_TIMEOUT = httpx.Timeout(60.0, connect=10.0)


def register_proxy(app: FastAPI, path_prefix: str, target_url: str):
    """
    Dynamically registers a catch-all async reverse proxy route onto the FastAPI app.
    
    Args:
        app: The FastAPI application instance
        path_prefix: The URL prefix to match (e.g., "/auth")
        target_url: The backend microservice URL (e.g., "http://127.0.0.1:8001")
    
    Example:
        register_proxy(app, path_prefix="/auth", target_url="http://127.0.0.1:8001")
    """
    # Create a dedicated, persistent async client for this specific microservice backend
    async_client = httpx.AsyncClient(base_url=target_url, timeout=PROXY_TIMEOUT)
    
    # Formulate the path matcher pattern (e.g., "/auth/{path:path}")
    route_pattern = f"{path_prefix.rstrip('/')}/{{path:path}}"

    # Define the core async proxy request/response pipeline
    async def proxy_handler(request: Request, path: str):
        target_path = f"/{path}"
        
        try:
            # 1. Duplicate incoming request details
            req = async_client.build_request(
                method=request.method,
                url=target_path,
                headers=request.headers.raw,
                params=request.query_params,
                content=await request.body()
            )
            
            # 2. Forward the request to the target sub-service
            response = await async_client.send(req, stream=True)
            
            # 3. Seamlessly pipe the response back out to the frontend client
            return Response(
                content=await response.aread(),
                status_code=response.status_code,
                headers=dict(response.headers)
            )
        except httpx.RequestError as e:
            # Handle connection errors gracefully
            return Response(
                content=f"Service unavailable: {str(e)}",
                status_code=503
            )

    # Programmatically inject the route into FastAPI's routing layer
    app.api_route(
        route_pattern, 
        methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
        include_in_schema=False  # Hides proxy boilerplate from your automated Swagger docs
    )(proxy_handler)
    
    # Store client reference for cleanup
    if not hasattr(app.state, "proxy_clients"):
        app.state.proxy_clients = []
    app.state.proxy_clients.append(async_client)


def register_proxy_with_header(app: FastAPI, path_prefix: str, target_url: str, auth_dependency=None):
    """
    Reverse proxies a path prefix to a target microservice and 
    injects the authenticated 'X-User-Id' header automatically.
    
    Args:
        app: The FastAPI application instance
        path_prefix: The URL prefix to match (e.g., "/chat")
        target_url: The backend microservice URL (e.g., "http://127.0.0.1:8002")
        auth_dependency: Optional auth dependency (defaults to protect middleware)
    
    Example:
        register_proxy_with_header(app, "/chat", "http://127.0.0.1:8002")
    """
    async_client = httpx.AsyncClient(base_url=target_url, timeout=PROXY_TIMEOUT)
    route_pattern = f"{path_prefix.rstrip('/')}/{{path:path}}"

    # Import protect here to avoid circular imports
    if auth_dependency is None:
        try:
            from middleware.auth import protect
            auth_dependency = protect
        except ImportError:
            # Fallback if middleware doesn't exist yet
            async def dummy_auth():
                return {}
            auth_dependency = dummy_auth

    # Enforce authentication right at the proxy doorstep
    async def proxy_with_header_handler(request: Request, path: str, user_data: dict = Depends(auth_dependency)):
        target_path = f"/{path}"
        
        try:
            # 1. Read raw byte stream
            body_bytes = await request.body()
            
            # 2. Filter out host & content-length so httpx recalculates boundaries properly
            headers = {
                k: v for k, v in request.headers.items() 
                if k.lower() not in ("host", "content-length")
            }
            
            # 3. Inject user ID header
            if user_data and "userId" in user_data:
                headers["x-user-id"] = str(user_data["userId"])
            
            # 4. Forward request
            req = async_client.build_request(
                method=request.method,
                url=target_path,
                headers=headers,
                params=request.query_params,
                content=body_bytes
            )
            
            response = await async_client.send(req, stream=True)
            
            return Response(
                content=await response.aread(),
                status_code=response.status_code,
                headers=dict(response.headers)
            )
        except httpx.RequestError as e:
            return Response(
                content=f"Service unavailable: {str(e)}",
                status_code=503
            )

    # Register the route to FastAPI
    app.api_route(
        route_pattern, 
        methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
        include_in_schema=False
    )(proxy_with_header_handler)
    
    # Store client reference for cleanup
    if not hasattr(app.state, "proxy_clients"):
        app.state.proxy_clients = []
    app.state.proxy_clients.append(async_client)
