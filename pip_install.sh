#!/bin/bash
aws codeartifact login --tool pip --repository pip-packages --domain autopv --domain-owner 127138097769 --region us-east-1
pip install --upgrade pip -r requirements.txt