from fastapi import Depends,APIRouter
from src.tasks import controllers
from src.tasks.dtos import TaskSchema
from src.utils.db import get_db
from src.utils.helper import is_authenticated
from src.users.models import UserModel

task_routes = APIRouter(prefix="/tasks")


@task_routes.post("/create")
def create_task(body: TaskSchema,db=Depends(get_db),user:UserModel=Depends(is_authenticated)):
    return controllers.create_task(body,db,user)

@task_routes.get("/all_tasks")
def get_all_tasks(db=Depends(get_db),user:UserModel=Depends(is_authenticated) ):
  return controllers.get_tasks(db,user)

@task_routes.get("/specific/{task_id}")
def one_task(task_id:int, db=Depends(get_db),user:UserModel=Depends(is_authenticated)):
    return controllers.get_one_task(task_id,db)


@task_routes.put("/update_task/{task_id}")
def update_task(body: TaskSchema, task_id: int, db = Depends(get_db),user:UserModel=Depends(is_authenticated)):
    return controllers.update_task(body, task_id, db)
    
@task_routes.delete("/delete_task/{task_id}")
def delete_task(task_id: int, db = Depends(get_db),user:UserModel=Depends(is_authenticated)):
    return controllers.delete_task(task_id, db,user)

