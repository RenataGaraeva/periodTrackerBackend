from datetime import datetime
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel, create_engine, select

class UserBase(SQLModel):
    email: str | None

class User(UserBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    password: str | None

class UserPublic(UserBase):
    id: int

class UserCreate(UserBase):
    password: str

class UserUpdate(SQLModel):
    email: str | None = None
    password: str | None = None

sqlite_file_name = "periodtracker.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"
connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, echo = True)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

if __name__ == "__main__":
    create_db_and_tables()

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]

app = FastAPI(dependencies=[Depends(create_db_and_tables)])

@app.post('/users/', response_model=UserPublic)
def create_user(user: UserCreate, session: SessionDep) -> User:
    db_user = User.model_validate(user)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

@app.delete('/users/{user_id}')
def delete_user(user_id: int, session: SessionDep):
    user = session.get(User, user_id)
    if not user:
        return HTTPException(status_code = 404, detail = 'user not found')
    session.delete(user)
    session.commit()
    return 'user deleted'

@app.patch('/users/{user_id}')
def update_user(user_id: int, user: UserUpdate, session: SessionDep):
    db_user = session.get(User, user_id)
    if not db_user:
        return HTTPException(status_code=404, detail = 'user not found')
    user_data = user.model_dump(exclude_unset=True)
    db_user.sqlmodel_update(user_data)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


class PeriodPublic(SQLModel):
    start_date: datetime | None
    end_date: datetime | None
    user_id: int | None

class Period(PeriodPublic, table=True):
    id: int  | None = Field(primary_key=True)


@app.post('/periods/')
def create_period(period: PeriodPublic, session: SessionDep):
    db_period = Period.model_validate(period)
    session.add(db_period)
    session.commit()
    session.refresh()
    return 'period added'

@app.get('/periods/{user_id}', response_model = Period)
def get_periods(user_id: int, session: SessionDep):
   periods = session.get(Period, user_id)
   if not periods:
       return HTTPException(status_code=404, detail = 'Period not found')
   return periods

@app.delete('/periods/{user_id')
def delete_period(user_id: int, session: SessionDep):
    period = session.get(Period, user_id)
    if not period:
        return HTTPException(stasus_code=404, detail = "Period not found")
    session.delete(period)
    session.commit()
    session.refresh()
    return 'period deleted'

@app.patch('/period/{user_id}', response_model = Period)
def update_period(user_id: int, period: Period, session: SessionDep):
    period_db = session.get(Period, user_id)
    if not period_db:
        return HTTPException(status_code=404, detail='Period not found')
    period_data = period.model_dump(exclude_unset=True)
    period_db.sqlmodel_update(period_data)
    session.add(period_db)
    session.commit()
    session.refresh(period_db)
    return period_db