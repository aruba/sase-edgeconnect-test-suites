from api.common.apmgm_dependency import *

class SystemVxoaShaperInboundTemp(object):
    """
    Steps of this template:
    1. On appliance A, Configure shaper inbound
    2. Set and verify shaper inbound wan enable/max bandwidth/accuracy/traffic classes
    3. Restore shaper inbound config
    4. Restore appliance.
    author: jhuang
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

        if self.tb_para['testbed_type'] == 'hardware' and self.tb_para['PORTAL_ACCOUNT'] != "PVX100systest3" :
                self.wan_names = ['wan', 'twan0', 'twan1']
        else:
            self.wan_names = ['wan', 'wan0', 'wan1']

        # Interface names: valid should be like ['wan', 'wan0', 'wan1'] and invalid ['wan3']
        #self.wan_names = ['wan', 'wan0', 'wan1']

        # Config item: should be enable/disable/max-bandwidth/accuracy/traffic-class
        self.config_item = None
        # Config value:
        # enable/disable: empty
        # max-bandwidth: 0 ~ 100000000
        # accuracy: 0 ~ 1000000
        # traffic-class: 1 ~ 10
        self.config_value = None
        # Sub item: should be priority/min-bandwidth/excess-weight/max-bandwidth/max-wait
        self.sub_item = None
        # Sub value:
        # priority: 1 ~ 10
        # min-bandwidth: 0 ~ 100
        # excess-weight: 1 ~ 10000
        # max-bandwidth: 0 ~ 100
        # max-wait: 1 ~ 1000000
        self.sub_value = None
        # REST key: should be accuracy/enable/disable/traffic-class/max_bw
        self.rest_key = None
        # Sub key: should be max_bw/min_bw/priority/max_wait/excess
        self.sub_key = None
        # check error_msg in drive_data
        self.config_error = None
        self.init()

    def getInboundShapersByRest(self):
        # Get available inbound shapers
        self.step.genStep("Get inbound shapers config by REST")
        inbound_shapers = applianceGet(RestURL.SHAPERS_INBOUND)
        self.step.genInfo("Available inbound shapers: %s" % inbound_shapers)
        return inbound_shapers

    def getWanConfig(self, interface=None):
        # Get current wan config
        inbound_shapers = self.getInboundShapersByRest()
        wan_config = inbound_shapers[interface]
        self.step.genInfo("Current shaper inbound %s config: %s" % (interface, wan_config))
        return wan_config

    def verifyItemValue(self, interface=None):
        wan_config = self.getWanConfig(interface)
        if self.sub_item:
            # get sub item value by sub_key
            item_value = wan_config[self.rest_key][str(self.config_value)][self.sub_key]
            self.step.genStep("%s %s %s value: %s" % (self.rest_key, self.config_value, self.sub_item, item_value))
            # verify the sub value is the one you set
            self.step.genStep("set value: (%s), get value: (%s)" % (self.sub_value, item_value))
            assert_equal(item_value, self.sub_value)
        else:
            # get config item value by rest_key
            item_value = wan_config[str(self.rest_key)]
            # verify the config value is the one you set
            self.step.genStep("set value: (%s), get value: (%s)" % (self.config_value, item_value))
            assert_equal(item_value, self.config_value)

    def verifyConfigOrError(self, interface=None, response=None):
        if self.config_error:
            self.step.genStep("Verify Error '%s' should be in Response '%s'" % (self.config_error, response))
            assert_true(self.config_error in response)
        else:
            self.verifyItemValue(interface)

    def configShaperInbound(self):
        for name in self.wan_names:
            self.spsession.execute('shaper inbound %s enable' % name)
            cmd = 'shaper inbound %s %s' % (name, self.config_item)
            if self.config_value:
                cmd = cmd + ' %s' % self.config_value
            if self.sub_item:
                cmd = cmd + ' %s %s' % (self.sub_item, self.sub_value)
            self.step.genStep(cmd)
            response = self.spsession.execute(cmd)
            time.sleep(1)
            self.step.genStep('Config %s with Response: %s' % (name, response))
            # Verify Config or Error
            self.verifyConfigOrError(name, response)

    def systemVxoaShaperInboundTemp(self):
        self.step.genStep("Configure Shaper Inbound Start.")
        self.configShaperInbound()
        self.step.genStep("Configure Shaper Inbound End.")

    def tearDown(self):
        try:
            self.step.genStep('Restore Shaper Inbound Config.')
            for name in self.wan_names:
                # restore shaper inbound config to default
                self.step.genStep('No shaper inbound %s by default' % name)
                self.spsession.execute('no shaper inbound %s' % name)
                self.spsession.execute("write memory")
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass