import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_IDS,
    pytest.mark.test_tc13_IDS_alert
]
class TestIDS13(SystemIDSTemp, TestCase):
    """
    Verify IDS alerts.
    author: srath
    """

    def test_tc13_IDS_alert(self):
        data = self.get_IDS_rules()
        assert len(data) > 0, "No IDS rules found"
        self.addSecurityPolicy_GMS(self.sp1, src_zone="Default", dst_zone="Default", action="inspect")
        lines_before = self.check_suricata_log_lines(expected_pattern="ET SCAN")
        self.scan_ip(ip=self.flow_dst_ip1)
        lines_after = self.check_suricata_log_lines(expected_pattern="ET SCAN")
        assert int(lines_after) > int(lines_before), "Alert lines found after scan %s and Alert lines found before %s" % (lines_after, lines_before)