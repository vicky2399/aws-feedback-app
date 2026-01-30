#!/bin/bash
cd /home/ec2-user/backend
nohup python3 app.py > /dev/null 2>&1 &

