"""Run the web app with: python -m pick_one.web"""

from pick_one.web.app import create_app

if __name__ == "__main__":
    create_app().run()
