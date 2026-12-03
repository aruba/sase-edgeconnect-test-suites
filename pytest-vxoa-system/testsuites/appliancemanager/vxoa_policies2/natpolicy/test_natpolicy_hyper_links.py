import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_hyper_links
]
class TestNATPolicyHyperLinks(unittest.TestCase):
    """
    Verify hyper links showed in nat policy page can navigate to the correct pages.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
            
    def test_natpolicy_hyper_links(self):
        nat = Nat()
        natel = dict(list(nat.ens.items())+list(nat.el.items()))
        links_sec = nat.be.icon(attr=natel['icon link_div']).xpath
        self.step.genStep('Click on link "%s"' % natel['link title_widget_acl'])
        nat.be.link(ui_name=natel['link title_widget_acl'], section=links_sec).click()
        nat.waitWaitingDialogInvisiable()
        self.step.genStep('Verify page "%s" is navigated.' % nat.be.el['vxoa_conf_acl']['text title'])
        assert_true(nat.be.text(ui_name=nat.be.el['vxoa_conf_acl']['text title'], section=nat.be.icon(attr=natel['icon ttl_sec']).xpath).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
