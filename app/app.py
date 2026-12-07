from sqlalchemy import select
from fastapi import FastAPI,HTTPException,File,UploadFile,Depends,Form
from app.schema import postcreate,postresponse
from app.db import Post,create_db_and_tables,get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app:FastAPI):
    await create_db_and_tables()
    yield




app = FastAPI(lifespan=lifespan)

@app.get("/welcome to our website")
def welcome():
    return {"message": "Welcome to our website!"}

text_posts=[{
        1:{"title": "A Day in the City",
        "description": "Exploring the city and capturing beautiful moments.",
        "media_type": "video",
        "category": "Lifestyle",
        }
    },
{
       2:{ "title": "Beautiful Nature",
        "description": "Nature reminds us to appreciate life.",
        "media_type": "photo",
        "category": "Nature",
       }
       
    },
{
       3:{"title": "Coding Workspace",
        "description": "Building something meaningful, one line at a time.",
        "media_type": "photo",
        "category": "Technology",
        } 
    }
]


@app.get("/posts")
def get_all_posts(limit:int=None):
    if limit:
        return text_posts[:limit]
    return text_posts                      # this is how we can get posts using limit up to what we want to see.


@app.get("/posts/{id}")
def get_posts_by_id(id: int):
    for post in text_posts:
        if id in post:
            return post[id]

    raise HTTPException(
        status_code=404,
        detail="Post not found"           # this is how we can get data using unique id.
    )


@app.post("/posts")
def create_post(post:postcreate):
    new_post = {"title":post.title, "content":post.content}
    text_posts[max(text_posts.keys())+1]=new_post
    return new_post                               # this is how we can create new posts or some data.


@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    caption: str = Form(""),
    session: AsyncSession = Depends(get_async_session)
):

    new_post = Post(
        caption=caption,
        url="dummy url",
        file_name="dummy name",
        file_type="photo"
    )

    session.add(new_post)
    await session.commit()
    await session.refresh(new_post)

    return new_post 


@app.get("/feed")
async def get_feed(session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(select(Post).order_by(Post.created_at.desc()))
    posts = [row[0] for row in result.all()]

    posts_data=[]
    for post in posts:
        posts_data.append({
            "id": str(post.id),
            "caption": post.caption,
            "url": post.url,
            "file_name": post.file_name,
            "file_type": post.file_type,
            "created_at": post.created_at.isoformat()
        })
    return {"posts": posts_data}