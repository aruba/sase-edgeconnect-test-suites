import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.TestOptPolicyHyperLinks
]
class TestOptPolicyHyperLinks(unittest.TestCase):
    """
    Verify hyper links can navigate to the correct pages
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
            
    def test_optPolicyHyperLinks(self):
        opt = Optimization()
        optel = dict(list(opt.ens.items())+list(opt.el.items()))
        link_page = {optel['link access_lists']:opt.be.el['vxoa_conf_acl']['text title'],
                     optel['link route_policy']:opt.be.el['vxoa_conf_route_policy']['text title'],
                     optel['link qos_policy']:opt.be.el['vxoa_conf_qos']['text title']}
        
        sec_all = opt.be.icon(attr=optel['icon whole_page']).xpath
        for link in list(link_page.keys()):
            self.step.genStep('Click on link "%s"' % link)
            opt.be.link(ui_name=link, section=sec_all).click(2)
            opt.waitWaitingDialogInvisiable()
            self.step.genStep('Verify page "%s" is navigated' % link_page[link])
            assert_true(opt.be.text(ui_name=link_page[link], section=opt.be.icon(attr=optel['icon title_sec']).xpath).is_displayed())
            self.step.genStep('Go back to page "%s"' % optel['text title'])
            opt.menu.select()
            opt.waitWaitingDialogInvisiable()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
