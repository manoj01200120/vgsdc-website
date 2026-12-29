import multiprocessing

bind = "unix:/run/vgsdc/gunicorn.sock"
workers = min(multiprocessing.cpu_count() * 2 + 1, 9)
timeout = 60
max_requests = 1000
max_requests_jitter = 100
accesslog = None  # Nginx already keeps an access log.
errorlog = "-"
control_socket_disable = True  # The service manager handles control; no extra socket needed.
