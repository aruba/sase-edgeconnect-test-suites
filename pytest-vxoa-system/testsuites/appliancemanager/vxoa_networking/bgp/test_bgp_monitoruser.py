import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.bgp,
    pytest.mark.test_bgp_monitoruser,
    pytest.mark.monitoruser
]
class TestbgpMonitorUser(VxoaMonitorUserTemp,unittest.TestCase):
    """
    Verify monitor user can not do any operation in Configuration-bgp page
    author: zzhou
    """
    def init(self):
        self.page = ConfBgp()

    def config(self):
        self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        self.page.be.switch(ui_name=self.page.el['switch def_enable'],section=self.el_section).set(True)
        seg = "%s.%s.%s.%s" % (random.randint(1,126), random.randint(1,254), random.randint(1,254),random.randint(1,254))
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_route'],section=self.el_section).set(seg)
        asn = random.randint(1,3999)
        self.ip = "%s.%s.%s.%s" % (random.randint(1,126), random.randint(1,254), random.randint(1,254),random.randint(1,254))
        self.page.be.button(ui_name=self.page.el['button def_add']).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_ip'],section=self.page.el['section p_add']).set(self.ip)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_asn'],section=self.page.el['section p_add'],num=2).set(asn)
        self.page.be.button(ui_name=self.page.el['button p_add'],section=self.page.el['section p_add']).click(1)
        
    def verify(self):
        results = self.page.parseBgpRest()
        assert_true(self.ip not in results)

    def test_BgpMonitorUser(self):
        self.vxoaMonitorUserTemp()


        
