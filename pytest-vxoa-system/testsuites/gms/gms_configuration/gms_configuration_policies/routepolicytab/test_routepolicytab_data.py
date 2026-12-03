import pytest
from api.common.gms_apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.routepolicytab,
    pytest.mark.test_routepolicytab_data,
    pytest.mark.sanity_test
]
class TestRoutePolicyTabData(ReportDataTemp,unittest.TestCase):
    """
    Verify the report data is correct when adding/modifying/deleting entries in Route Policy tab
    author: rwei
    """
    def init(self):
        self.report = RoutePolicyTabGms()
        self.vxoa = RouteAp()
        
    def add(self):
        self.vxoa.tb.delete()
        for priority in ['10', '20', '30', '40']:
            self.vxoa.be.button(ui_name=self.vxoa.el['button def_add_entry']).click()
            mc = 'Protocol tcp,  Interface lan0,  Source IP/Subnet %s/32,  Dest IP/Subnet %s/32' % (genIpAddr()[0], genIpAddr()[0])
            self.vxoa.tb.set(value={self.vxoa.el['table hdr_prio']:priority,
                                    self.vxoa.el['table hdr_match_criteria']: mc,
                                    self.vxoa.el['table hdr_dest']:'',
                                    self.vxoa.el['table hdr_comment']:genRandomChar('alphabet', 8)
                             })
        self.vxoa.be.button(ui_name=self.vxoa.el['button def_apply']).click(1)
        self.vxoa.waitWaitingDialogInvisiable(10)
        
    def modify(self):
        for priority in ['10', '20', '30', '40']:
            mc = 'Protocol udp,  Interface lan1,  Source IP/Subnet %s/32,  Dest IP/Subnet %s/32' % (genIpAddr()[0], genIpAddr()[0])
            self.vxoa.tb.set(row=priority, value={
                             self.vxoa.el['table hdr_match_criteria']: mc,
                             self.vxoa.el['table hdr_dest']:'',
                             self.vxoa.el['table hdr_comment']:genRandomChar('alphabet', 8)
                             })
        self.vxoa.be.button(ui_name=self.vxoa.el['button def_apply']).click(1)
        self.vxoa.waitWaitingDialogInvisiable(10)
        
    def delete(self):
        self.vxoa.tb.delete()
        self.vxoa.be.button(ui_name=self.vxoa.el['button def_apply']).click(1)
        self.vxoa.waitWaitingDialogInvisiable(10)
        
    def test_RoutePolicyTabData(self):
        self.reportDataTemp()
