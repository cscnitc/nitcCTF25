import requests

# TODO modify `your_text`
your_text = "i love luke <3"

r = requests.post("http://localhost:5000/check", json={"text": your_text})
print(r.text)
