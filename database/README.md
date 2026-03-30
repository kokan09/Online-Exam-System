# Database Setup & Deployment

## Local (MySQL)
1. Install MySQL 8+
2. `mysql -u root -p < setup.sql`
3. Update backend/.env: DB_PASSWORD=yourpass

Default admin: **admin** / **admin123**

## Production Deployment
| Provider | Free Tier | Notes |
|----------|-----------|-------|
| [PlanetScale](https://planetscale.com) | 5GB | MySQL-compatible, Branches |
| [Supabase](https://supabase.com) | 500MB | Postgres (adapt schema) |
| [Neon](https://neon.tech) | 0.5GB | Serverless Postgres |
| [Railway](https://railway.app) | $5 credit | MySQL plugin |

### PlanetScale Example
1. Create DB → Connect → New branch `main`
2. Copy schema (no AUTO_INCREMENT for distributed)
3. `pnpm i @planetscale/database`
4. Update models.py driver

## Backup
```bash
mysqldump -u root -p online_exam_db > backup.sql
```

Use backend init_db() for schema migrations in prod.
