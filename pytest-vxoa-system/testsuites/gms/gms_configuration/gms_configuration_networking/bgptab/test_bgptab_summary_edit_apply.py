import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.bgptab,
    pytest.mark.test_bgptab_summary_edit_apply
]
class TestBgpTabSummaryEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in BGP Summary tab works well.
    author: llei
    """

    def init(self):
        self.report = BgpTab()
        self.report.vel = self.report.be.el['vxoa_conf_bgp']
        self.conf_settings = []

    def extra(self):
        self.enable = self.report.be.checkbox(ui_name=self.report.vel['checkbox def_enable'], section=self.edit_section, axes='following-sibling', ignore_hidden=True)
        self.autonomous = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_system'], section=self.edit_section, axes='following-sibling', ignore_hidden=True)
        self.router = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_route'], section=self.edit_section, axes='following-sibling', ignore_hidden=True)
        self.bgp_peer = self.report.be.checkbox(ui_name=self.report.vel['checkbox def_bgp_peer'], section=self.edit_section, axes='following-sibling', ignore_hidden=True)

        self.rs_enable = self.enable.value
        self.rs_autonomous = self.autonomous.value
        self.rs_router = self.router.value
        self.rs_bgp_peer = self.bgp_peer.value

        self.columns = list(self.report.be.dict_filter(self.report.el, ['table edit', 'table re_local', 'table re_remote', 'table bgp_state', 'table bgp_details']).values())

    def config(self):
        self.enable.set(True if self.enable.value == False else False)
        self.autonomous.set(random.randint(0, 65535))
        self.router.set(genIpAddr()[0])
        self.bgp_peer.set(True if self.bgp_peer.value == False else False)
        self.conf_settings = [self.app_name, 'Yes' if self.enable.value == True else 'No', self.autonomous.value, self.router.value]

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        self.report.be.checkbox(ui_name=self.report.vel['checkbox def_enable'], section=self.edit_section, axes='following-sibling', ignore_hidden=True).set(self.rs_enable)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox def_system'], section=self.edit_section, axes='following-sibling', ignore_hidden=True).set(self.rs_autonomous)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox def_route'], section=self.edit_section, axes='following-sibling', ignore_hidden=True).set(self.rs_router)
        self.report.be.checkbox(ui_name=self.report.vel['checkbox def_bgp_peer'], section=self.edit_section, axes='following-sibling', ignore_hidden=True).set(self.rs_bgp_peer)

        self.report.be.button(ui_name=self.report.vel['button def_apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_BgpTabSummaryEditApply(self):
        self.gmsEditApplyTemp()