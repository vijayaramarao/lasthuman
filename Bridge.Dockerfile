FROM python:3.14-slim
RUN pip install --no-cache-dir meshtastic==2.7.11
COPY bridge.py /bridge.py
USER 1000:1000
ENTRYPOINT ["python","/bridge.py"]
