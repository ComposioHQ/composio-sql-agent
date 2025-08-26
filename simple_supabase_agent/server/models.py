from pydantic import BaseModel, Field

class RunSupabaseAgentRequest(BaseModel):
    user_id: str = Field(
        ...,
        description="The user id of the user to run the Supabase agent for.",
    )
    prompt: str = Field(
        ...,
        description="The prompt to run the Supabase agent for.",
    )

class CreateSupabaseConnectionRequest(BaseModel):
    user_id: str = Field(
        ...,
        description="The user id of the user to create a supabase connection for.",
    )
    auth_config_id: str = Field(
        ...,
        description="The auth config id of the user to create a supabase connection for.",
    )

class WaitForConnectionRequest(BaseModel):
    user_id: str = Field(
        ...,
        description="The user id of the user to wait for a supabase connection for.",
    )
    connection_id: str = Field(
        ...,
        description="The connection id of the user to wait for a supabase connection for.",
    )

class ExecuteSupabaseQueryRequest(BaseModel):
    user_id: str = Field(
        ...,
        description="The user id of the user to send a supabase message to.",
    )
    ref: str = Field(
        ...,
        description="The ref of the supabase project to execute the Supabase query on.",
    )
    query: str = Field(
        ...,
        description="The Supabase query to execute.",
    )

