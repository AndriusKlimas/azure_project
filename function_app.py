import azure.functions as func
import logging
import json

# app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)
app = func.FunctionApp()



@app.function_name(name="HttpTrigger1")
@app.route(route="hello", auth_level=func.AuthLevel.FUNCTION)
@app.queue_output(arg_name="msg", queue_name="outqueue", connection="AzureWebJobsStorage")
@app.cosmos_db_output(arg_name="outputDocument", database_name="my-database", container_name="my-container", connection="CosmosDB")
def test_function(req: func.HttpRequest, msg: func.Out[func.QueueMessage],
    outputDocument: func.Out[func.Document]) -> func.HttpResponse:
     logging.info('Python HTTP trigger function processed a request.')
     logging.info('Python Cosmos DB trigger function processed a request.')
     name = req.params.get('name')
     if not name:
        try:
            req_body = req.get_json()
        except ValueError:
            pass
        else:
            name = req_body.get('name')

     if name:
        outputDocument.set(func.Document.from_dict({"id": name, "name": name}))
        msg.set(name)
        return func.HttpResponse(f"Hello {name}!")
     else:
        return func.HttpResponse(
                    "Please pass a name on the query string or in the request body",
                    status_code=400
                )

@app.route(route="HttpExample")
@app.cosmos_db_output(arg_name="outputDocument", database_name="my-database", container_name="my-container", connection="CosmosDB")
def HttpExample(req: func.HttpRequest, outputDocument: func.Out[func.Document]) -> func.HttpResponse:
    logging.info('Python HTTP trigger function processed a request.')

    # Try to get JSON body
    req_body = {}
    try:
        req_body = req.get_json()
    except ValueError:
        pass

    # Extract name (from query params or JSON body)
    name = req.params.get('name') or req_body.get('name')
    if not name:
        name = "Guest"
    else:
        name = name.title()

    # Extract email (from query params or JSON body)
    email = req.params.get('email') or req_body.get('email')
    if not email:
        email = ""
    else:
        email = email.lower()

    # Extract age (from query params or JSON body)
    age = req.params.get('age') or req_body.get('age')
    if not age:
        age = "not provided"
    else:
        try:
            age = int(age)
        except (ValueError, TypeError):
            age = "not provided"

    # Write document to Cosmos DB
    document = {
        "id": name,
        "name": name,
        "email": email,
        "age": age
    }
    outputDocument.set(func.Document.from_dict(document))

    response_body = {
        "name": name,
        "email": email,
        "age": age
    }

    return func.HttpResponse(
        json.dumps(response_body),
        status_code=200,
        mimetype="application/json"
    )