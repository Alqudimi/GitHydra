"""GitHydra Web Dashboard - Flask application.

Security notes:
- The server binds to 127.0.0.1 by default so it is only reachable from the
  local machine. Pass --host 0.0.0.0 explicitly if you really need LAN access.
- Debug mode is OFF by default (the Werkzeug debugger allows arbitrary code
  execution and must never be enabled on a network-exposed server).
- If the GITHYDRA_WEB_TOKEN environment variable is set, every /api/* request
  must authenticate with it (header "X-GitHydra-Token" or ?token=...).
"""

from flask import Flask, request, jsonify
import os

from githydra.web.blueprints.core import core_bp
from githydra.web.blueprints.git_ops import git_ops_bp
from githydra.web.blueprints.analytics import analytics_bp
from githydra.web.blueprints.ai import ai_bp


def _get_auth_token():
    """Read the optional API token from the environment (None = auth off)."""
    return os.environ.get("GITHYDRA_WEB_TOKEN") or None


def _client_token():
    """Extract the token provided by the client, if any."""
    return (
        request.headers.get("X-GitHydra-Token")
        or request.args.get("token")
        or ""
    )


def create_app(repo_path='.', auth_token=None):
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.urandom(24)
    app.config['REPO_PATH'] = repo_path
    # Token can come from the environment or be injected in tests
    app.config['AUTH_TOKEN'] = auth_token if auth_token is not None else _get_auth_token()

    @app.before_request
    def _require_token():
        # Static pages and assets stay open; only /api/* is protected when a
        # token is configured, because those endpoints mutate the repository.
        if app.config['AUTH_TOKEN'] and request.path.startswith('/api/'):
            provided = _client_token()
            if provided != app.config['AUTH_TOKEN']:
                return jsonify({'success': False, 'error': 'Unauthorized'}), 401
        return None

    app.register_blueprint(core_bp, url_prefix='/')
    app.register_blueprint(git_ops_bp, url_prefix='/api/git')
    app.register_blueprint(analytics_bp, url_prefix='/api/analytics')
    app.register_blueprint(ai_bp, url_prefix='/api/ai')

    return app


def run_web_server(repo_path='.', host='127.0.0.1', port=5000, debug=False):
    app = create_app(repo_path)
    print("🚀 GitHydra Web Dashboard starting...")
    print(f"📁 Repository: {os.path.abspath(repo_path)}")
    print(f"🌐 Server: http://{host}:{port}")
    if debug:
        print("⚠️  Debug mode is ON - do not expose this server to a network!")
    if app.config['AUTH_TOKEN']:
        print("🔐 API token protection: enabled")
    else:
        print("ℹ️  API token protection: disabled (set GITHYDRA_WEB_TOKEN to enable)")
    app.run(host=host, port=port, debug=debug)


if __name__ == '__main__':
    run_web_server()
