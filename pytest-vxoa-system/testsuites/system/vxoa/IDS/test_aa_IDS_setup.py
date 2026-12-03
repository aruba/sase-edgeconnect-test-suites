import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_IDS,
    pytest.mark.test_aa_IDS_setup,
    pytest.mark.IDS_sanity
]
class TestIDSSetup(SystemIDSTemp, TestCase):
    """
    Setup for IDS testcases.
    author: srath
    """

    def test_aa_IDS_setup(self):
        self.create_label(type="lan", name="Voice", active=True)
        self.create_label(type="wan", name="LTE", active=True)
        self.create_label(type="wan", name="INET1", active=True)
        self.create_label(type="wan", name="INET2", active=True)
        #self.add_suricata_license()
        self.reboot_appliances(appliances=self.ids_sps_name)
        self.enable_ids()
        self.add_zones(zones=['ids_zone'])
        self.createBIO()
        self.applyBIO()