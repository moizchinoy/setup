.PHONY: build create create-ssh run run-tmux rm clean rebuild

.DEFAULT_GOAL := help

help:
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

# Variables for easy updates
iname = pristine
name = robin-hood

build: ## Build image [iname=pristine]
	podman build -t $(iname) .

create: ## Start container [name=robin-hood] [iname=pristine]
	podman run -itd --hostname $(name) --name $(name) $(iname)

create-ssh: ## Start container with host SSH keys [name=robin-hood] [iname=pristine]
	podman run -itd --hostname $(name) -v "$$SSH_AUTH_SOCK:$$SSH_AUTH_SOCK:Z" -e SSH_AUTH_SOCK="$$SSH_AUTH_SOCK" --name $(name) $(iname)

run: ## Open bash shell inside container [name=robin-hood]
	podman exec -it $(name) bash

run-tmux: ## Open tmux session inside container [name=robin-hood]
	podman exec -it $(name) tmux attach-session -t main || podman exec -it $(name) tmux new-session -s main

rm: ## Stop and delete container [name=robin-hood]
	podman rm -f $(name)

clean: rm ## Remove container and delete image [name=robin-hood] [iname=pristine]
	podman rmi $(iname)

rebuild: clean build create ## Full reset: wipe everything and start fresh
