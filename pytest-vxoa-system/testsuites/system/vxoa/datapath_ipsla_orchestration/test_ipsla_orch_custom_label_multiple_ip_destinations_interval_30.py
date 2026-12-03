import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_orch,
    pytest.mark.test_ipsla_orch_custom_label_multiple_ip_destinations_interval_30
]
class TestIpslaOrchCustomLabelMultipleIPDestinationsInterval30(SystemVxoaIPSLAOrchTemp,TestCase):
    """
    VXOA-31023: use custom labels, configure label as hitachi_Internet, select custom label for internet breakout and add rule with multiple IP destinations; keep-alive/up threshold/down threshold/interval = 1/1/30/30 sec
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][1]
        self.destination = (lab_credentials.get('ip_0385') + "," + lab_credentials.get('ip_0147'))
        self.monitor_interface = "hitachi_Internet"
        self.new_Label = {
            "wan": {"1": {"name": "MPLS", "active": True}, "2": {"name": "Internet", "active": True}, "3": {"name": "LTE", "active": True}, "6": {"name": self.monitor_interface, "active": True}},
            "lan": {"4": {"name": "Voice","active": True}, "5": {"name": "Data", "active": True}}
            }

    def before(self):
        self.addNewLabel()
        # Verify new lable added and applied to appliances
        assert_true(self.verifyAddedLables())
        self.setLabelToAppliances()

    def setLabelToAppliances(self):
        self.step.genStep('Use custom labels to appliances.')
        wan_labels = self.gmsrest.getWANLabels()
        list(map(lambda x: x.execute('interface wan0 label %s' % wan_labels[self.monitor_interface]), self.spsessions))
        time.sleep(10)

        self.step.genStep('Reset wan0 ...')
        self.spsessions[0].execute('system router rtr3 ip %s label 6' % self.spa_wan0)
        self.spsessions[1].execute('system router rtr3 ip %s label 6' % self.spb_wan0)
        time.sleep(10)

    def after(self):
        self.step.genStep('Restore labels to appliances.')
        wan_labels = self.gmsrest.getWANLabels()
        list(map(lambda x: x.execute('interface wan0 label %s' % wan_labels[self.drive_data['wan_labels'][0]]), self.spsessions))
        time.sleep(10)

        self.delNewLabel()

    def test_IpslaOrchCustomLabelMultipleIPDestinationsInterval30(self):
        self.systemVxoaIPSLAOrchTemp()
