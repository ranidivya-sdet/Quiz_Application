# run.py
"""
Quiz Game Application Launcher
"""

if __name__ == '__main__':
    from app import app
    
    # Run the Flask development server
    print("Starting Quiz Game on http://127.0.0.1:5000")
    print("Press CTRL+C to quit")
    
    app.run(
        debug=False,
        use_reloader=False,
        host='127.0.0.1',
        port=5000,
        threaded=True
    )