# Frontend guide

## Sign up and login

The sidebar includes:

- a **Sign up** form
- a **Log in** form
- a **Log out** button
- optional service token settings for advanced admin/API use

Normal browser use should rely on sign-up + login, not on manually pasted bearer tokens.

## Protected data loading

After login, the frontend automatically loads:

- provider status
- profile
- documents
- drafts
- presets
- observability where permitted

If the logged-in account is not `owner` or `admin`, some admin-only diagnostics may remain unavailable while the normal user workflows still work.
