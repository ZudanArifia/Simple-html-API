from locust import HttpUser, task, between

SIZES = ["10kb", "100kb", "1mb", "5mb", "10mb"]

class HtmlSizeUser(HttpUser):
	wait_time = between(0.5, 1.5)

	@task(5)
	def get_small(self):
		self.client.get("/html/10kb.html")
		self.client.get("/html/100kb.html")

	@task(3)
	def get_medium(self):
		self.client.get("/html/1mb.html")

	@task(1)
	def get_large(self):
		self.client.get("/html/5mb.html")
		self.client.get("/html/10mb.html")

	@task(1)
	def index(self):
		self.client.get("/")
