import os
import subprocess
import datetime
import shutil
import boto3
from botocore.exceptions import NoCredentialsError

# Configuration settings
wordpress_path = '/var/www/html/wordpress'
backup_path = '/var/backups/wordpress'
db_name = 'wordpress_db'
db_user = 'wordpressuser_user'
db_password = 'wordpressSuperSecurePassword'
db_host = 'localhost'
s3_bucket = 'your-s3-bucket-name'  # Update this with your S3 bucket name
s3_region = 'us-west-1'  # Update with the correct region

# Create a backup directory if it doesn't exist
if not os.path.exists(backup_path):
    os.makedirs(backup_path)

# Generate timestamp
now = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')

# Define backup filenames
site_backup_file = os.path.join(backup_path, f'wordpress_files_{now}.tar.gz')
db_backup_file = os.path.join(backup_path, f'wordpress_db_{now}.sql')
final_backup_file = os.path.join(backup_path, f'wordpress_backup_{now}.tar.gz')

# Step 1: Backup WordPress files
subprocess.run(['tar', '-czf', site_backup_file, wordpress_path])

# Step 2: Backup WordPress database
subprocess.run(['mysqldump', '-h', db_host, '-u', db_user, f'-p{db_password}', db_name, '-r', db_backup_file])

# Step 3: Combine both backups into one compressed archive
subprocess.run(['tar', '-czf', final_backup_file, site_backup_file, db_backup_file])

# Step 4: Clean up temporary backup files
os.remove(site_backup_file)
os.remove(db_backup_file)

# Step 5: Backup locally
local_backup_copy = os.path.join('/path/to/another/backup/location', f'wordpress_backup_{now}.tar.gz')
shutil.copy(final_backup_file, local_backup_copy)

# Step 6: Upload the backup to AWS S3 (Cloud Storage)
s3_client = boto3.client('s3', region_name=s3_region)

try:
    s3_client.upload_file(final_backup_file, s3_bucket, f'wordpress_backup/{now}.tar.gz')
    print(f'Backup uploaded to S3 bucket: {s3_bucket}')
except FileNotFoundError:
    print("Backup file not found.")
except NoCredentialsError:
    print("AWS credentials not found.")
except Exception as e:
    print(f"An error occurred: {e}")

# Step 7: Optionally upload to another cloud storage (e.g., Google Drive, Dropbox, etc.)

# Step 8: Print success message
print(f'Backup completed successfully. Backup file: {final_backup_file}')
