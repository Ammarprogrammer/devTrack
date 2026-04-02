#We import a tool called BaseSettings from a library called pydantic_settings. This tool helps us manage our application's settings, such as database connection details and security keys, in a structured way. By using BaseSettings, we can easily load these settings from environment variables or a .env file, making our application more flexible and secure.
from pydantic_settings import BaseSettings

#We create a class called Settings
#It inherits from BaseSettings — meaning it gets all the .env reading power
class Settings(BaseSettings):
    database_url: str #We say "I expect a value called database_url and it must be a string (text)" Pydantic will look in .env for DATABASE_URL and load it her
    secret_key: str
    algorithm: str = "HS256" #We set a default value for algorithm, so if it's not in .env, it will use "HS256"
    access_token_expire_minutes: int = 30

    class Config:
        env_file = ".env" #This tells Pydantic to look for a file named .env in the same directory as this code to load the settings from

settings = Settings()