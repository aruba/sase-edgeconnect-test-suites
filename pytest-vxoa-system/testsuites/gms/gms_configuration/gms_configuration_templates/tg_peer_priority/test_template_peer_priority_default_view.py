import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_peer_priority,
    pytest.mark.test_template_peer_priority_default_view,
    pytest.mark.sanity_test
]
class TestTemplatePeerPriorityDefaultView(unittest.TestCase):
    """
    sel-1158:Verify the default view of "Peer Priority" is correct
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_TemplatePeerPriorityDefaultView(self):
        tg = TemplateGroups()
        menu = Menu()
        menu.open(tg.menu_nav[0],tg.menu_nav[1])
        tg_el = tg.be.el["gms_templates"]
        el = tg.be.el["gms_templates_peer_priority"]
        tg.tb(index=el['table peer_name'])

        temp = tg.el["link tn_peer_priority"]
        self.step.genStep("Switch to '%s' template" % temp)
        tg.switchTemplate(temp)
        
        self.step.genStep("Verify web elements are displayed.")
        text_elements = tg.be.dict_filter(el,["text title","inputbox search","button def_add_entry"])
        temp_content = tg.be.icon(attr=tg_el["icon temp_content"],comment='Template Content').loc
        for val in list(text_elements.values()):
            self.step.genInfo("Verify text '%s' is displayed." % val)
            assert_true(tg.be.text(ui_name=val,section=temp_content).is_displayed())

        expect_tg_header = [el['table peer_name'],el['table priority'],'']
        tb_header = tg.tb.header
        self.step.genStep("Verify '%s' table header is correct." % el['text title'])
        self.step.genInfo("Expect data: %s, actual data: %s." % (expect_tg_header,tb_header))
        assert_equal(expect_tg_header,tb_header)
            
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
