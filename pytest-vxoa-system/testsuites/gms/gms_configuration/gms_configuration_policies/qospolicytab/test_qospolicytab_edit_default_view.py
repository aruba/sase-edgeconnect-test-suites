import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.qospolicytab,
    pytest.mark.test_qospolicytab_edit_default_view
]
class TestQosPolicyTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Edit dialog in QoS Policy tab.
    author: rwei
    """
    def init(self):
        self.report = QosTab()
        self.report.vel = self.report.be.el['vxoa_conf_qos']
        self.exp_btn_status = {self.report.vel['button def_add_map']:True, self.report.vel['button def_del_map']:False, 
                               self.report.vel['button def_rename_map']:True, self.report.vel['button def_add_entry']:True}
        
    def test_QosPolicyTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
