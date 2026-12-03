import lab_credentials
from api.common.gms_dependency import *
import random

class TgIpv6ValidationTemp(object):
    """
    Steps of this template:
    1. Add a new entry
    2. Verify the invalid ipv6 address and mask format is not acceptable.
    3. Verify following combinations:
        [ipv4 addr, ipv6 addr],
        [ipv6 addr, ipv4 addr]]
    author: rwei
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.temp = None
        self.temp_el = None
        self.pri_column = None
        self.src = None
        self.dest = None
        
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.is_textarea = False
        self.page = TemplateGroups()
        self.init()
        menu = Menu()
        menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        self.step.genStep("Switch to '%s' template." % self.temp)
        self.page.switchTemplate(self.temp)
        
    def tgIpv6ValidationTemp(self):
        self.before()

        self.step.genStep('Add a new entry.')
        self.page.be.button(ui_name='Add Rule').click(1)
        
        val_msg = [['Source IP/Subnet 2000:/64', self.temp_el['text ipv6_src_few_part']],
                   [('Source IP/Subnet 2000:::/64'), self.temp_el['text ipv6_src_colon']],
                   ['Source IP/Subnet 20000::/64', self.temp_el['text ipv6_src_invalid_hex']],
                   [('Source IP/Subnet ' + lab_credentials.get('ip6_0063') + '/-1'), self.temp_el['text ipv6_src_mask_range']],
                   [('Source IP/Subnet ' + lab_credentials.get('ip6_0063') + '/129'), self.temp_el['text ipv6_src_mask_range']],
                   [('Source IP/Subnet ' + lab_credentials.get('ip6_0063') + '/a'), self.temp_el['text ipv6_src_mask_char']],
                   [('Source IP/Subnet ' + lab_credentials.get('ip6_0063') + '/'), self.temp_el['text invalid_ip_mask']],
                   ['Dest IP/Subnet 2000:/64', self.temp_el['text ipv6_dst_few_part']],
                   [('Dest IP/Subnet 2000:::/64'), self.temp_el['text ipv6_dst_colon']],
                   ['Dest IP/Subnet 20000::/64', self.temp_el['text ipv6_dst_invalid_hex']],
                   [('Dest IP/Subnet ' + lab_credentials.get('ip6_0063') + '/-1'), self.temp_el['text ipv6_dst_mask_range']],
                   [('Dest IP/Subnet ' + lab_credentials.get('ip6_0063') + '/129'), self.temp_el['text ipv6_dst_mask_range']],
                   [('Dest IP/Subnet ' + lab_credentials.get('ip6_0063') + '/a'), self.temp_el['text ipv6_dst_mask_char']],
                   [('Dest IP/Subnet ' + lab_credentials.get('ip6_0063') + '/'), self.temp_el['text invalid_ip_mask']],
                   [(('Source IP/Subnet ' + lab_credentials.get('ip6_0063') + '/64,  Dest IP/Subnet ') + lab_credentials.get('ip_0012') + '/24'), self.temp_el['text src_dest_not_match']],
                   [('Source IP/Subnet ' + lab_credentials.get('ip_0012') + ('/24,  Dest IP/Subnet ' + lab_credentials.get('ip6_0063') + '/64')), self.temp_el['text src_dest_not_match']]
                   ]
        
        for val, msg in val_msg:
            self.step.genStep("Input %s" % val)
            self.page.tb.set(value={self.mc: val})
            assert_true(self.page.be.text(ui_name=msg).is_displayed())
            self.page.be.button(ui_name=self.page.be.el['common_element']['button cancel'],
                                section=self.page.be.icon(attr=self.page.be.el['common_element']['icon btn_set']).xpath).click(1)
        
        self.after()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
