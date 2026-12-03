import pytest
from api.common.gms_apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.aclstab,
    pytest.mark.test_aclstab_data
]
class TestACLSTabData(ReportDataTemp,unittest.TestCase):
    """
    Verify the report data is correct when adding/modifying/deleting entries in Access Lists tab
    author: rwei
    """
    def init(self):
        self.report = ACLSTabGms()
        self.vxoa = AclAp()
        
    def add(self):
        self.vxoa.delAllACLs()
        self.step.genStep('Add an ACL')
        self.vxoa.be.button(ui_name=self.vxoa.el['button def_add_acl']).click(1)
        self.vxoa.be.inputbox(ui_name=self.vxoa.el['inputbox acl_name'], ignore_hidden=True).set(genRandomChar('alphabet', 8))
        self.vxoa.be.button(ui_name=self.vxoa.el['button add']).click()
        for priority in ['10', '20', '30', '40']:
            self.vxoa.be.button(ui_name=self.vxoa.el['button def_add_entry']).click()
            mc = 'Protocol tcp,  Interface lan0,  Source IP/Subnet %s/32,  Dest IP/Subnet %s/32' % (genIpAddr()[0], genIpAddr()[0])
            self.vxoa.tb.set(value={self.vxoa.el['table hdr_prio']:priority,
                                    self.vxoa.el['table hdr_match_criteria']: mc,
                                    self.vxoa.el['table hdr_permit']:'',
                                    self.vxoa.el['table hdr_comment']:genRandomChar('alphabet', 8)
                             })
        self.vxoa.be.button(ui_name=self.vxoa.el['button def_apply']).click(1)
        self.vxoa.waitWaitingDialogInvisiable(10)
        
    def modify(self):
        for priority in ['10', '20', '30', '40']:
            mc = 'Protocol udp,  Interface lan1,  Source IP/Subnet %s/32,  Dest IP/Subnet %s/32' % (genIpAddr()[0], genIpAddr()[0])
            self.vxoa.tb.set(row=priority, value={
                             self.vxoa.el['table hdr_match_criteria']: mc,
                             self.vxoa.el['table hdr_permit']:'',
                             self.vxoa.el['table hdr_comment']:genRandomChar('alphabet', 8)
                             })
        self.vxoa.be.button(ui_name=self.vxoa.el['button def_apply']).click(1)
        self.vxoa.waitWaitingDialogInvisiable(10)
        
    def delete(self):
        self.vxoa.delAllACLs()
        self.vxoa.be.button(ui_name=self.vxoa.el['button def_apply']).click(1)
        self.vxoa.waitWaitingDialogInvisiable(10)
        
    def verifyDelete(self):
        self.step.genStep("Verify the table data is correct")
        self.ui_rep = self.report.tb.data()
        self.ap_rst = [['', self.app1['name'].upper(), self.report.el['text no_table_data']]]
        
    def test_ACLSTabData(self):
        self.reportDataTemp()
