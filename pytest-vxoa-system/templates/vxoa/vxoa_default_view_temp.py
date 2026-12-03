from api.common.apmgm_dependency import *

class VxoaDefaultViewTemp(object):
    """
    Steps of this template:
    1. Verify page title.
    2. Verify default elements are displayed(The variable names of default element in UIElements.conf which are include 'def_' key word).
        If you define the button status in 'self.exp_btn_status', this template will verify the status also.
    3. Verify the help content is displayed after clicking the help link.
    4. Verify the table header(The variable names with 'table ' key word in UIElements.conf).
    5. Click the widget link(key word:'link def_widget_') in the page, and verify the target page is opened and the title is correct.
    6. Repect step 5 to verify all widget link in the test page.
    
    *7. You can overload 'before' and 'after' method to add more testing steps.
    
    Note: The variable names of default element in UIElements.conf need to add 'def_' key word.
    author: wchen
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        #Define 'self.exp_btn_status' to set the expected status of buttons, True for 'enabled', False for 'disabled'.
        #e.g.: self.exp_btn_status = {'button1':False,'button2':True,'button3':True}
        
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
    
    def restore(self):
        #Hook the 'restore' method for restoring settings after testing.
        pass
    
    def verify_title(self):
        if 'text title' in list(self.page.el.keys()):
            self.step.genStep("Verify the title is '%s'." % self.page.el['text title'])
            assert_true(self.page.el['text title'] in self.page.be.icon(attr=self.common_el['icon main_content_title']).text)
    
    def el_is_displayed(self):
        #Hook the 'el_is_displayed' method for verifying the status of inputbox,select,checkbox,raido button,icon and textarea
        #Note: The status of button, link and text do not need to verify in this method.
        pass
    
    def get_table_header(self):
        """
        By default, this method is suitable for the page which has no table or only one table.
        If the table has more than one table, please overload this method.
        e.g.:
        self.exp_hdrs=[[tb1_exp_hdr1,tb1_exp_hdr2],[tb2_exp_hdr1,tb2_exp_hdr2]]
        self.act_hdrs = [[tb1_act_hdr1,tb1_act_hdr2],[tb2_act_hdr1,tb2_act_hdr2]]
        """
        self.exp_hdrs = [list(self.page.be.dict_filter(self.page.el, ['table ']).values())]
        if [x for x in self.exp_hdrs if x]:
            self.act_hdrs = [[x for x in self.page.tb.header if x]]

    def verify_button_link_text_status(self):
        """
        Verify status of button, link and text
        """
        for key,val in list(self.page.be.dict_filter(self.page.el,['button def_','link def_','text def_']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            try:
                tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section)
            except:
                tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val)
            assert_true(tgt_el.is_displayed())
            if val in self.exp_btn_status and tgt_el.type == 'button':
                self.step.genInfo("Verify '{0}' is {1}.".format(val,"enabled" if self.exp_btn_status[val] else "disabled"))
                assert_true(tgt_el.is_enabled() == self.exp_btn_status[val])
            if val in self.exp_link_status:
                self.step.genInfo("Verify '{0}' is {1}.".format(val, "enabled" if self.exp_link_status[val] else "disabled"))
                if self.exp_link_status[val]:
                    assert_true('Disabled' not in tgt_el.attr_class)
                else:
                    assert_true('Disabled' in tgt_el.attr_class)

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.el_section = None
        self.title_section = None
        self.link_section = None
        self.help_section = None
        self.verify_button_link_text_status_needed = True
        self.exp_btn_status = {}
        self.exp_link_status = {}
        self.help_link = False
        self.target_url = {}
        self.init()
        
    def vxoaDefaultViewTemp(self):
        self.before()
        common_el = self.common_el = self.page.be.el['common_element']
        #Verify page title
        self.verify_title()
        
        #Verify status of inputbox,select,checkbox,raido button,icon and textarea
        self.step.genStep("Verify all elements are displayed.")
        self.el_is_displayed()

        if self.verify_button_link_text_status_needed:
            self.verify_button_link_text_status()
        
        #Verify the help link.
        if self.help_link:
            self.step.genStep("Verify the help link(%s) and help content are displayed." % common_el['text help'])
            self.step.genInfo("Verify the help link(%s) is displayed." % common_el['text help'])
            assert_true(self.page.be.text(ui_name=common_el['text help'],comment='Help link', section=self.help_section if self.help_section else self.page.el['text title']).is_displayed())
            
            self.step.genInfo("Click the help link, and check the help content is displayed.")
            self.page.be.text(ui_name=common_el['text help'],comment='Help link', section=self.help_section if self.help_section else self.page.el['text title']).click()
            assert_true(self.page.be.icon(attr=common_el['icon help_content'],comment='Help content', section=self.help_section if self.help_section else self.page.el['text title']).is_displayed())
            
            self.step.genInfo("Click the help link, and check the help content is disappeared.")
            self.page.be.text(ui_name=common_el['text help'],comment='Help link', section=self.help_section if self.help_section else self.page.el['text title']).click()
            assert_false(self.page.be.icon(attr=common_el['icon help_content'],comment='Help content', section=self.help_section if self.help_section else self.page.el['text title']).is_displayed())
            
        #Verify the table header is correct.
        self.get_table_header()
        if [x for x in self.exp_hdrs if x]:
            for exp_hdr, act_hdr in zip(self.exp_hdrs,self.act_hdrs):
                self.step.genStep("Verify the table header is correct.")
                self.step.genInfo("Expected: %s, actual: %s" % (sorted(exp_hdr),sorted(act_hdr)))
                assert_equal(sorted(exp_hdr),sorted(act_hdr))

        #Verify the widget link work properly.
        widget_links = list(self.page.be.dict_filter(self.page.el,'widget_').items())
        for key,val in widget_links:
            self.step.genStep("Click '%s' link." % val)
            try:
                self.page.be.auto_detect(element_type=key,ui_name=val,section= self.link_section if self.link_section else self.page.be.icon(attr=self.page.be.el['common_element']['icon links_div']).xpath).click(1)
            except:
                self.page.be.auto_detect(element_type=key, ui_name=val, section=self.link_section if self.link_section else self.page.be.icon(attr=self.page.be.el['vxoa_common_element']['icon menu']).xpath).click(1)

            self.step.genStep("Verify the url of target page is correct.")
            exp_url = self.target_url[val]
            act_url = Sel().currentURL()
            self.step.genInfo("Exp: %s, act: %s." % (exp_url, act_url))
            assert_true(exp_url in act_url)
            self.page.menu.select()
            self.page.waitWaitingDialogInvisiable()
            
        #Verify URL link work properly.
        url_links = list(self.page.be.dict_filter(self.page.el,'def_url_').items())
        if url_links != {}:
            urls = []
            for key, val in url_links:
                self.page.be.auto_detect(element_type=key,ui_name=val).click(10)
                urls.append(self.target_url[val].lower())
            urls.reverse()
            sel = Sel()
            winhdls = sel.getAllWindows()
            cur_urls = []
            for hdl in winhdls[1:]:
                sel.switchWindow(hdl)
                cur_urls.append(sel.currentURL().lower())
            assert_equal(urls, cur_urls)
            sel.switchWindow(winhdls[0])
        
        self.after()
        
    def tearDown(self):
        try:
            self.restore()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
