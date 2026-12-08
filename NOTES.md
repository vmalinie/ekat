1. python version needs to be at least 3.12.
2. [project.scripts]
ekat = "ekat:main"
3. pyproject gives upper level requirements, uv.lock lists all requirements and versions inside each requirements
4. create bloat. in github causes errors with other users
5. src/ekat/ points to project module source, root is only folder 


Why bare 'except' is worse than crashing?
    Because with 'except' one can bypass errors, typos etc. silently and 'except' just hides bugs and let code continue with misinformation.