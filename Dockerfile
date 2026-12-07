# HumanLean v0.1.0
# Pinned Lean image tag matching lean-toolchain. Python tooling uses the image's
# Python if present; otherwise install nothing beyond the standard library.
FROM leanprover/lean4:v4.35.0
WORKDIR /humanlean
COPY . .
RUN lake build && cd bounty && lake build && cd ../vendor/collatz-contfrac/atlas-lean && lake build FormalAtlas Solution NonVacuity Adversarial FormalAtlas.CollatzContFracTests
CMD ["python3", "-m", "humanlean", "verify", "--skip-lake"]
