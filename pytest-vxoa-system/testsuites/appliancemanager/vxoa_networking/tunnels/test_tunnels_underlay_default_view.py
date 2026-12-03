import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_tunnels_underlay_default_view
]
class TestTunnelsUnderlayDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of 'Configuration - tunnel-underlay' page.
    author: zzhou
    """
    def init(self):
        self.page = ConfTunnels(True)
        self.target_url = {self.page.el['link widget_monitor']:self.drive_data['urls'][0]}

    def before(self):
        self.page.be.button(ui_name=self.page.el['button def_underlay']).click(1)
        
    def get_table_header(self):
        self.page.genVariableHeader()
        self.exp_hdrs = [list(self.page.be.dict_filter(self.page.el, ['table a_']).values())]
        if [x for x in self.exp_hdrs if x]:
            self.act_hdrs = [[x for x in self.page.tb.header if x]]
            
    def test_tunnelUnderlayDefaultView(self):
        self.vxoaDefaultViewTemp()
