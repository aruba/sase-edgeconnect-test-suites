import pytest
from api.common.gms_apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.optimizationtab,
    pytest.mark.test_optimizationtab_data
]
class TestOptimizationPolicyTabData(ReportDataTemp,unittest.TestCase):
    """
    Verify the report data is correct when adding/modifying/deleting entries in Optimization Policy tab
    author: rwei
    """
    def init(self):
        self.report = OptimizationTabGms()
        self.vxoa = OptimizationAp()
        
    def add(self):
        self.vxoa.tb.delete()
        for priority in ['10', '20', '30', '40']:
            self.vxoa.be.button(ui_name=self.vxoa.el['button def_add_entry']).click()
            mc = 'Protocol tcp,  Interface lan0,  Source IP/Subnet %s/32,  Dest IP/Subnet %s/32' % (genIpAddr()[0], genIpAddr()[0])
            self.vxoa.tb.set(value={self.vxoa.el['table hdr_prio']:priority,
                                    self.vxoa.el['table hdr_match_criteria']: mc,
                                    self.vxoa.el['table hdr_nm']:'',
                                    self.vxoa.el['table hdr_pa']:'',
                                    self.vxoa.el['table hdr_comment']:genRandomChar('alphabet', 8)
                             })
        self.vxoa.be.button(ui_name=self.vxoa.el['button def_apply']).click(1)
        self.vxoa.waitWaitingDialogInvisiable(10)
        
    def modify(self):
        for priority in ['10', '20', '30', '40']:
            mc = 'Protocol udp,  Interface lan1,  Source IP/Subnet %s/32,  Dest IP/Subnet %s/32' % (genIpAddr()[0], genIpAddr()[0])
            self.vxoa.tb.set(row=priority, value={
                             self.vxoa.el['table hdr_match_criteria']: mc,
                             self.vxoa.el['table hdr_nm']:'',
                             self.vxoa.el['table hdr_pa']:'',
                             self.vxoa.el['table hdr_comment']:genRandomChar('alphabet', 8)
                             })
        self.vxoa.be.button(ui_name=self.vxoa.el['button def_apply']).click(1)
        self.vxoa.waitWaitingDialogInvisiable(10)
        
    def delete(self):
        self.vxoa.tb.delete()
        self.vxoa.be.button(ui_name=self.vxoa.el['button def_apply']).click(1)
        self.vxoa.waitWaitingDialogInvisiable(10)
        
    def verify(self):
        self.step.genStep("Verify the table data is correct")
        rest1 = applianceGet(self.report.rest)
        rest_config = [[self.app1['name'].upper(),rest1]]
        self.ap_rst = self.report.parseNeConfig(rest_config)
        self.ui_rep = self.report.tb.data(columns=list(self.report.be.dict_filter(self.report.el,['table edit','table tcp_detail']).values()), included=False)
        self.step.genInfo('GMS UI report data: %s, Rest data: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.ap_rst))
        
    def test_OptimizationPolicyTabData(self):
        self.reportDataTemp()
