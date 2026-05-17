#!/usr/bin/env python
"""Minimal WSGI app to test if the server works at all."""

def application(environ, start_response):
    status = '200 OK'
    headers = [('Content-type', 'text/plain')]
    start_response(status, headers)
    return [b"Hello World"]

if __name__ == '__main__':
    from waitress import serve
    print("Starting minimal WSGI app on 127.0.0.1:5000...")
    serve(application, host='127.0.0.1', port=5000)
