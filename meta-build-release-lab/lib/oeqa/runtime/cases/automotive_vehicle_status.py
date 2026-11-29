from oeqa.runtime.case import OERuntimeTestCase
from oeqa.core.decorator.depends import OETestDepends

class AutomotiveVehicleStatus(OERuntimeTestCase):
    @OETestDepends(["ssh.SSHTest.test_ssh"])
    def test_vehicle_status(self):
        code, arch = self.target.run("uname -m")
        self.assertEqual(code, 0)
        self.assertEqual(arch.strip(), "aarch64")
        code, version = self.target.run("vehicle-status-service --version")
        self.assertEqual(code, 0)
        self.assertIn("Application version: 0.1.0", version)
        code, revision = self.target.run("cat /usr/share/vehicle-status/SOURCE_REVISION")
        self.assertEqual(code, 0)
        self.assertRegex(revision.strip(), r"^[0-9a-f]{40}$")
        self.assertIn("Commit: " + revision.strip(), version)
        code, output = self.target.run("vehicle-status-service --self-test")
        self.assertEqual(code, 0)
        self.assertIn("Smoke test: PASS", output)
        code, output = self.target.run("vehicle-status-service 42 75")
        self.assertEqual(code, 0)
        self.assertEqual(output.strip(), "MOVING")
        code, _ = self.target.run("vehicle-status-service -1 75")
        self.assertEqual(code, 2)
