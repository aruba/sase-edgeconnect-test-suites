from api.common.apmgm_dependency import *

class VxoaTableRefreshTemp(object):
    """
    Steps of this template:
    1. Sleep 2 minutes and verify the refresh message.
    2. Click on "Refresh from appliance" button and verify the refresh message.
    3. Post data from Rest and then click 'Refresh' button.
    4. Verify the UI data equals to Rest data
    author: llei
    """
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
    
    def restore(self):
        #Hook the 'restore' method for restoring configuration.
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
        self.page.waitWaitingDialogInvisiable()

    def postData(self):
        #add or edit data by post data from rest
        pass
        
    def clickrefresh(self):
        self.page.be.button(ui_name=self.page.el['button refresh'],ignore_hidden=True).click(1)
        assert_equal(self.page.be.icon(attr=self.page.el['icon refresh_min_msg']).text, '')
        self.page.waitWaitingDialogInvisiable()

    def getRest(self):
        self.step.genStep('Get the rest data.')
        self.tb_rst = self.page.parseRest(applianceGet(self.page.rest, other_app='no'))

    def getUIData(self):
        self.step.genStep('Get UI data.')
        self.ui_rep = self.table.data(columns='',included=False)

    def verifyRest(self):
        self.step.genStep('Verify the UI data is consistent with Rest API. VXOA UI data: %s, Rest data: %s.' % (self.ui_rep, self.tb_rst))
        assert_equal(sorted(self.ui_rep),sorted(self.tb_rst))

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.init()
        self.table = self.page.tb

    def vxoaTableRefreshTemp(self):
        self.before()

        self.step.genStep('Sleep 2 minutes and verify the refresh message.')
        time.sleep(120)
        assert_equal(self.page.be.icon(attr=self.page.el['icon refresh_min_msg']).text, '2 mins')
        self.step.genStep('Click on "Refresh from appliance" button and verify the refresh message.')
        self.clickrefresh()

        self.step.genStep('Post data from Rest.')
        self.postData()

        self.page.be.button(ui_name=self.page.el['button refresh'],ignore_hidden=True).click(1)
        self.page.waitWaitingDialogInvisiable()
        self.getRest()
        self.getUIData()
        self.verifyRest()
        self.after()
        
    def tearDown(self):
        try:
            self.restore()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
