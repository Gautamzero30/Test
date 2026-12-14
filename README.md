# Test
for testing the GitHub actions and functionalities

## Check Git commit email

Before committing, verify that Git's author and committer identities use your
verified GitHub email:

```sh
python3 git_identity_check.py --email you@example.com
```

Run it from another directory by passing the repository path:

```sh
python3 git_identity_check.py --email you@example.com --repo /path/to/repository
```
