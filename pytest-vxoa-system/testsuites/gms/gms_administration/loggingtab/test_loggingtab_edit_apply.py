import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.loggingtab,
    pytest.mark.test_loggingtab_edit_apply
]
class TestLoggingTabEditApply(GmsEditApplyTemp, unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in logging report works well.
    author: llei
    """

    def init(self):
        self.report = LoggingTab()
        self.report.vel = self.report.be.el['vxoa_support_log_set']


    def config(self):
        self.log_section_cfg = self.report.be.icon(attr=self.report.vel['section log_section_cfg']).xpath
        self.log_section_fac = self.report.be.icon(attr=self.report.vel['section log_section_fac']).xpath
        self.log_section_receiver = self.report.be.icon(attr=self.report.vel['section log_section_receiver']).xpath

        self.min_level = self.report.be.select(ui_name=self.report.vel['text log_cfg_min_level'], section=self.log_section_cfg)
        self.max_size = self.report.be.inputbox(ui_name=self.report.vel['text log_cfg_max_size'], section=self.log_section_cfg)
        self.keep_num = self.report.be.inputbox(ui_name=self.report.vel['text log_cfg_keep_num'], section=self.log_section_cfg)

        self.fac_system = self.report.be.select(ui_name=self.report.vel['text log_fac_system'], section=self.log_section_fac)
        self.fac_audit = self.report.be.select(ui_name=self.report.vel['text log_fac_audit'], section=self.log_section_fac)
        self.fac_flow = self.report.be.select(ui_name=self.report.vel['text log_fac_flow'], section=self.log_section_fac)

        self.report.vtb = self.report.tb(table=self.log_section_receiver)

        min_level = random.choice(self.min_level.options)
        max_size = 20
        keep_num = 20
        fac_system = random.choice(self.fac_system.options)
        fac_audit = random.choice(self.fac_audit.options)
        fac_flow = random.choice(self.fac_flow.options)
        self.min_level.set(min_level)
        self.max_size.set(max_size)
        self.keep_num.set(keep_num)

        self.fac_flow.set(fac_flow)
        self.fac_system.set(fac_system)
        self.fac_audit.set(fac_audit)
        ip1 = (lab_credentials.get('ip_3022'))
        min1 = 'Info'
        fac1 = 'local0'
        ip2 = (lab_credentials.get('ip_3024'))
        min2 = 'Info'
        fac2 = 'local1'

        self.report.vtb.delete()
        self.report.be.button(ui_name=self.report.vel['button def_add'], section=self.log_section_receiver).click()
        self.report.vtb.set(value={self.report.vel['table hdr_rcv']:ip1 , self.report.vel['table hdr_min']: min1, self.report.vel['table hdr_fac']: fac1})
        self.report.be.button(ui_name=self.report.vel['button def_add'], section=self.log_section_receiver).click()
        self.report.vtb.set(value={self.report.vel['table hdr_rcv']:ip2 , self.report.vel['table hdr_min']: min2, self.report.vel['table hdr_fac']: fac2})

        self.conf_settings = [self.app_name, min_level, str(max_size), str(keep_num),fac_system,fac_audit,fac_flow,ip1,min1,fac1,ip2,min2,fac2]
        self.step.genInfo("self.conf_settings===%s."%self.conf_settings)

    def verify(self):
        self.step.genStep("Verify the table data is correct")
        self.app1 = ApMgmGlobals.getAppliance()
        config_rest1 = applianceGet(self.report.rest[0], other_app='no')
        receiver_rest1 = applianceGet(self.report.rest[1], other_app='no')
        rest_config = [[self.app1['name'].upper(),config_rest1]]
        rest_receiver = [[self.app1['name'].upper(),receiver_rest1]]
        config_val = self.report.parseNeConfig(rest_config)
        receiver = self.report.parseNeConfig(rest_receiver, flag='receiver')
        config_val[0].extend(receiver[0][1:])
        self.ap_rst = config_val

        self.ui_rep = self.report.tb.data(columns=self.columns,included=False)
        #self.ui_rep = self.report.tb.data(columns=self.report.be.dict_filter(self.report.el,'table edit').values(), included=False)
        self.step.genInfo('GMS UI report data: %s, Rest data: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(self.ui_rep[0] in self.ap_rst)

    def rebootAppliance(self):
        time.sleep(30)
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        self.report.vtb.delete()
        self.log_section_cfg = self.report.be.icon(attr=self.report.vel['section log_section_cfg']).xpath
        self.log_section_fac = self.report.be.icon(attr=self.report.vel['section log_section_fac']).xpath
        self.log_section_receiver = self.report.be.icon(attr=self.report.vel['section log_section_receiver']).xpath

        self.min_level = self.report.be.select(ui_name=self.report.vel['text log_cfg_min_level'], section=self.log_section_cfg)
        self.max_size = self.report.be.inputbox(ui_name=self.report.vel['text log_cfg_max_size'], section=self.log_section_cfg)
        self.keep_num = self.report.be.inputbox(ui_name=self.report.vel['text log_cfg_keep_num'], section=self.log_section_cfg)

        self.fac_system = self.report.be.select(ui_name=self.report.vel['text log_fac_system'], section=self.log_section_fac)
        self.fac_audit = self.report.be.select(ui_name=self.report.vel['text log_fac_audit'], section=self.log_section_fac)
        self.fac_flow = self.report.be.select(ui_name=self.report.vel['text log_fac_flow'], section=self.log_section_fac)

        self.report.vtb = self.report.tb(table=self.log_section_receiver)

        min_level = 'Info'
        max_size = 50
        keep_num = 30
        fac_system ='local1'
        fac_audit = 'local0'
        fac_flow = 'local2'
        self.min_level.set(min_level)
        self.max_size.set(max_size)
        self.keep_num.set(keep_num)

        self.fac_flow.set(fac_flow)
        self.fac_system.set(fac_system)
        self.fac_audit.set(fac_audit)
        self.report.be.button(ui_name=self.report.vel['button apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_LoggingTabEditApply(self):
        self.gmsEditApplyTemp()