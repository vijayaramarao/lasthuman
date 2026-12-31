FROM python:3.14-slim
RUN pip install --no-cache-dir aprslib==0.7.2
COPY aprs_rx.py /app/
USER 1000:1000
ENTRYPOINT ["python","/app/aprs_rx.py"]
