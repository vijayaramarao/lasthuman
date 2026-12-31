FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY monitor.py lhgit.py home.py rescue.py lab.py simulate.py drop.py fieldnotes.py console.py node.py watch.py smoke.py test_node.py ./
ENV HOME=/data
WORKDIR /data
USER 1000:1000
ENTRYPOINT ["python","/app/node.py"]
