FROM python:3.14-slim
RUN pip install --no-cache-dir aprslib==0.7.2 pillow==13.0.0
COPY seq.png atlas.py aprs_rx.py /app/
USER 1000:1000
ENTRYPOINT ["python","/app/aprs_rx.py"]
