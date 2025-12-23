import shutil
import tempfile
from git import Repo

def clone_repo(url):
    temp_dir = tempfile.mkdtemp()
    try:
        Repo.clone_from(url, temp_dir)
    except Exception:
        return None
    return temp_dir

def delete_repo(path):
    try:
        shutil.rmtree(path)
    except:
        pass