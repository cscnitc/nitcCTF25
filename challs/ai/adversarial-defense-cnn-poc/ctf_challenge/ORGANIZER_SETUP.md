# CTF Challenge Setup Instructions (For Organizers)

## Overview


### 1. Train the Model

Train the clean model that will be used in the challenge:

```bash
# Navigate to the parent directory (where the notebook is)
cd ..

# Run the notebook cells to train the model
# OR use the simplified training script:
cd ctf_challenge
python train_model.py
```

This will create a `clean_models/clean_model.pth` file.

### 2. Copy Model to Challenge Directory

```bash
# From the ctf_challenge directory
cp ../clean_models/clean_model.pth ./clean_models/clean_model.pth
```

Or create a symlink:
```bash
ln -s ../clean_models/clean_model.pth ./clean_models/clean_model.pth
```

### 3. Set the Flag

Edit `server.py` and change the flag:

```python
FLAG = os.environ.get('FLAG', 'flag{your_custom_flag_here}')
```

Or set it as an environment variable:
```bash
export FLAG='flag{adv3rs4r1al_m4st3r_1337}'
```

### 4. Test the Server Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
python server.py
```

Test it works:
```bash
curl http://localhost:5000/health
curl http://localhost:5000/info
```

### 5. Deploy to Production

#### Option A: Docker Deployment (Recommended)

Create a `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY server.py .
COPY clean_models/ ./clean_models/

# Expose port
EXPOSE 5000

# Set flag as environment variable
ENV FLAG="flag{your_flag_here}"

# Run server
CMD ["python", "server.py"]
```

Build and run:
```bash
docker build -t adversarial-ml-ctf .
docker run -p 5000:5000 -e FLAG="flag{your_flag}" adversarial-ml-ctf
```

#### Option B: Direct Deployment

On your server:
```bash
# Install dependencies
pip install -r requirements.txt

# Set flag
export FLAG='flag{your_flag_here}'

# Run with gunicorn for production
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 server:app
```

#### Option C: Cloud Platform (e.g., Google Cloud Run, AWS ECS)

1. Containerize using Docker
2. Push to container registry
3. Deploy to your cloud platform
4. Set FLAG as environment variable in cloud console

### 6. Distribute Challenge Files to Participants

Participants should get:
- `README.md` (participant instructions)
- `train_model.py` (to train their own model)
- `attack_example.py` (example attack code)
- `requirements.txt`

**DO NOT GIVE THEM**:
- `server.py` (contains the flag!)
- `ORGANIZER_SETUP.md` (this file)
- Your trained `clean_model.pth`

You can create a release package:
```bash
mkdir ctf_release
cp README.md train_model.py attack_example.py requirements.txt ctf_release/
tar -czf adversarial-ml-challenge.tar.gz ctf_release/
```

### 7. Update Challenge Description

Include in your CTF platform:

**Challenge Name**: Adversarial Machine Learning

**Points**: [Your choice - suggest 300-500 points for medium difficulty]

**Category**: AI/ML, Adversarial

**Description**:
```
Can you fool a neural network? Generate adversarial examples that cause 
our CNN classifier to misclassify MNIST digits. Successfully trick the 
model to get the flag!

Server: http://[YOUR_SERVER_IP]:5000
Files: [Download link to adversarial-ml-challenge.tar.gz]

Check /info endpoint for detailed instructions.
```

## Monitoring & Maintenance

### Check Server Health

```bash
curl http://[SERVER_IP]:5000/health
```

### View Logs

If using Docker:
```bash
docker logs -f [container_id]
```

If using systemd:
```bash
journalctl -u adversarial-ml-ctf -f
```

### Rate Limiting (Optional)

To prevent abuse, add rate limiting:

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["100 per hour"]
)

@app.route('/submit', methods=['POST'])
@limiter.limit("10 per minute")
def submit_adversarial():
    # ... existing code
```

### Clear Submission Cache

The server caches submissions to prevent spam. To clear:

```python
# Add this endpoint to server.py (admin only!)
@app.route('/admin/clear_cache', methods=['POST'])
def clear_cache():
    global submission_cache
    submission_cache = {}
    return jsonify({'message': 'Cache cleared'})
```

## Testing the Challenge

Before releasing, test that:

1. ✅ Server responds to all endpoints
2. ✅ `/predict` correctly classifies clean images
3. ✅ `/submit` accepts adversarial examples
4. ✅ Flag is returned on successful attack
5. ✅ Participants can train their own model
6. ✅ Example attack script works

Test script:
```bash
# Test all endpoints
python attack_example.py
```

## Expected Solution

Participants should:
1. Train their own model using `train_model.py`
2. Use FGSM, PGD, or C&W attacks from `torchattacks` library
3. Generate adversarial examples that fool the model
4. Submit via `/submit` endpoint
5. Receive the flag

**Estimated solve time**: 30-90 minutes for experienced ML practitioners

## Troubleshooting

**Issue**: Model not found error  
**Solution**: Ensure `clean_models/clean_model.pth` exists in the correct location

**Issue**: CUDA out of memory  
**Solution**: Use CPU mode or reduce batch sizes

**Issue**: Server crashes under load  
**Solution**: Use gunicorn with multiple workers or implement rate limiting

**Issue**: Participants can't solve it  
**Solution**: Check hints in `/info` endpoint, ensure FGSM with eps=0.3 works

## Security Notes

1. **Flag Security**: Never commit the real flag to git. Use environment variables.
2. **Input Validation**: The server validates image format and size.
3. **DOS Protection**: Consider rate limiting for production.
4. **Model Security**: Don't expose model weights via API.

## Cleanup After CTF

```bash
# Stop server
docker stop [container_id]

# Remove container
docker rm [container_id]

# Clean up files
rm -rf models/ data/
```

## Contact

If you have issues setting up this challenge, contact [your email/discord].

---

Good luck running the CTF! 🚀
