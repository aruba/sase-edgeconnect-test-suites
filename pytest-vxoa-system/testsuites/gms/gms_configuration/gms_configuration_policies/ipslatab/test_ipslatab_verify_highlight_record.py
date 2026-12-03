import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.ipslatab,
    pytest.mark.test_ipslatabVerifyHighlight
]
class TestIpslatabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked--Ip SLA.
    author: bdong
    """
    def init(self):
        self.report = IpslaTab()
        self.key_header = [self.report.el['table monitor']]

    def addRecord(self):
        self.step.genStep('Add some test records.')
        self.sp_ses = ApplianceSession(self.sp)
        cmd1 = 'ip-tracking action DN_ACTION_subnet-rmv_4 attributes type=subnet-rmv;port-name=lan0'
        cmd2 = 'ip-tracking action DN_ACTION_subnet-rmv_8 attributes type=subnet-rmv;port-name=lan1'
        cmd3 = 'ip-tracking manager MGR_port-monitor_2 attributes operation=OPR_port-monitor_3;up-action=def-subnet;dn-action=DN_ACTION_subnet-rmv_4;interval=30'
        cmd4 = 'ip-tracking manager MGR_port-monitor_6 attributes operation=OPR_port-monitor_7;up-action=def-subnet;dn-action=DN_ACTION_subnet-rmv_8;interval=30'
        cmd5 = 'ip-tracking operation OPR_port-monitor_3 attributes type=port-monitor;port-name=lan0'
        cmd6 = 'ip-tracking operation OPR_port-monitor_7 attributes type=port-monitor;port-name=lan1'
        self.sp_ses.execute(cmd1)
        self.sp_ses.execute(cmd2)
        self.sp_ses.execute(cmd3)
        self.sp_ses.execute(cmd4)
        self.sp_ses.execute(cmd5)
        self.sp_ses.execute(cmd6)

    def deleteRecord(self):
        self.step.genStep('Delete the test record.')
        cmd1 = 'no ip-tracking action DN_ACTION_subnet-rmv_4'
        cmd2 = 'no ip-tracking action DN_ACTION_subnet-rmv_8'
        cmd3 = 'no ip-tracking manager MGR_port-monitor_2'
        cmd4 = 'no ip-tracking manager MGR_port-monitor_6'
        cmd5 = 'no ip-tracking operation OPR_port-monitor_3'
        cmd6 = 'no ip-tracking operation OPR_port-monitor_7'
        self.sp_ses.execute(cmd1)
        self.sp_ses.execute(cmd2)
        self.sp_ses.execute(cmd3)
        self.sp_ses.execute(cmd4)
        self.sp_ses.execute(cmd5)
        self.sp_ses.execute(cmd6)
        self.sp_ses.close()

    def test_IpslatabVerifyHighlight(self):
        self.reportEditHighlightTemp()
