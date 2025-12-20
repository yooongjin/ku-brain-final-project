
## Build the docker image
```
# build docker image
docker build -t ku-brain-final .
# run docker
docker run --rm -it -p 8888:8888 ku-brain-final jupyter lab --ip=0.0.0.0 --port=8888 --no-browser --allow-root
```

## Run from docker hub
```
# pull docker image
docker pull tmspr3693/ku-brain-final

# run docker
docker run --rm -it -p 8888:8888 tmspr3693/ku-brain-final jupyter lab --ip=0.0.0.0 --port=8888 --no-browser --allow-root
```