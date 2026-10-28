#!/usr/bin/env python3
"""Package a host CLI with a scoped SPDX inventory; this is not the ARM64 image."""
import datetime
import hashlib
import io
import json
import pathlib
import platform
import subprocess
import tarfile
root = pathlib.Path(__file__).resolve().parents[1]
out = root / "out/release"
out.mkdir(parents=True, exist_ok=True)
rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
subprocess.run(["git", "diff", "--exit-code", "HEAD", "--", "lib", "service", "VERSION", "LICENSE"], cwd=root, check=True)
version = (root / "VERSION").read_text().strip()
bin_dir = pathlib.Path(subprocess.check_output(["bazel", "info", "--config=release", "bazel-bin"], cwd=root, text=True).strip())
binary = bin_dir / "service/vehicle_status_service"
text = subprocess.check_output([str(binary), "--version"], text=True)
if f"Commit: {rev}" not in text or f"Application version: {version}" not in text:
    raise SystemExit("binary version/revision mismatch")
name = f"vehicle-status-{version}-linux-{platform.machine()}.tar.gz"
with tarfile.open(out / name, "w:gz") as tar:
    for path, target in [(binary, "bin/vehicle-status-service"), (root/"LICENSE", "LICENSE")]:
        tar.add(path, arcname=target, recursive=False)
binary_sha = hashlib.sha256(binary.read_bytes()).hexdigest()
sbom = {
 "spdxVersion": "SPDX-2.3", "dataLicense": "CC0-1.0", "SPDXID": "SPDXRef-DOCUMENT",
 "name": "vehicle-status-host-application",
 "documentNamespace": f"https://example.invalid/spdx/vehicle-status/{rev}/{binary_sha}",
 "creationInfo": {"creators": ["Tool: automotive-build-release-lab"], "created": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
 "documentDescribes": ["SPDXRef-App"],
 "packages": [{"name":"vehicle-status-service", "SPDXID":"SPDXRef-App", "versionInfo":version,
 "downloadLocation":"NOASSERTION", "filesAnalyzed":True, "licenseConcluded":"MIT", "licenseDeclared":"MIT",
 "copyrightText":"NOASSERTION", "packageVerificationCode":{"packageVerificationCodeValue":hashlib.sha1(hashlib.sha1(binary.read_bytes()).hexdigest().encode()).hexdigest()},
 "comment":"Application binary inventory only. Dynamic runtime/OS dependencies are not enumerated; use Yocto create-spdx for image scope."}],
 "files":[{"SPDXID":"SPDXRef-Binary", "fileName":"./bin/vehicle-status-service", "checksums":[{"algorithm":"SHA256", "checksumValue":binary_sha},{"algorithm":"SHA1", "checksumValue":hashlib.sha1(binary.read_bytes()).hexdigest()}], "fileTypes":["BINARY"], "licenseConcluded":"MIT", "licenseInfoInFiles":["NOASSERTION"], "copyrightText":"NOASSERTION"}],
 "relationships":[{"spdxElementId":"SPDXRef-App", "relationshipType":"CONTAINS", "relatedSpdxElement":"SPDXRef-Binary"}]
}
(out / "sbom.spdx.json").write_text(json.dumps(sbom, indent=2)+"\n")
(out / "manifest.json").write_text(json.dumps({"version":version,"commit":rev,"architecture":platform.machine(),"scope":"host CLI, not Yocto image","binary_sha256":binary_sha},indent=2)+"\n")
checks = [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}" for f in sorted(out.iterdir()) if f.name != "SHA256SUMS" and f.is_file()]
(out / "SHA256SUMS").write_text("\n".join(checks)+"\n")
print(out)
