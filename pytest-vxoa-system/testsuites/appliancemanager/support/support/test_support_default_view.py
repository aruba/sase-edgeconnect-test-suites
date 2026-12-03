import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.tech_support,
    pytest.mark.TestSupportDefaultView
]
class TestSupportDefaultView(unittest.TestCase):
    """
    Verify the default view of Support page is correct
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
            
    def test_SupportDefaultView(self):
        support = SupportSupport()
        
        self.step.genStep('Verify title is correct.')
        assert_equal(support.be.icon(attr=support.el['icon title']).text, support.el['text title'])
        
        self.step.genStep('Verify below elements are displayed.')
        for val in list(support.be.dict_filter(support.el, ['text title', 'icon title', 'icon content'], False).values()):
            self.step.genInfo('"%s" is displayed.' % val)
            assert_true(support.be.text(ui_name=val, section=support.be.icon(attr=support.el['icon content']).xpath).is_displayed())
        
        self.step.genStep('Verify Model, Serial Number, Release from Rest URL are displayed in the UI.')
        rest_data = applianceGet(RestURL.SYSTEM_INFO)
        items = ['model', 'serial', 'release']
        for i in items:
            self.step.genInfo('"%s" is displayed.' % rest_data[i])
            assert_true(support.be.text(ui_name=rest_data[i]).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
