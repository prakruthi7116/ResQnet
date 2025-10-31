# Use the official AWS Lambda Python base image
FROM public.ecr.aws/lambda/python:3.10

# Copy the requirements file
COPY requirements.txt .

# Install the Python libraries
RUN pip install -r requirements.txt

# Copy your function code and ML models
COPY lambda_function.py .
COPY wildfire_model_v2.joblib .
COPY flood_model.joblib .
COPY earthquake_model_final_deployable_lambda.joblib .

# Set the command to run your Lambda function handler
CMD [ "lambda_function.lambda_handler" ]