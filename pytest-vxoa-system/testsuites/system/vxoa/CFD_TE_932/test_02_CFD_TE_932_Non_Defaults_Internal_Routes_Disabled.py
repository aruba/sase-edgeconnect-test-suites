import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

from templates.vxoa.system_vxoa_TE_1076_VXOA_67995 import *


pytestmark = [
    pytest.mark.te_932_Non_Default_Subnet,
    pytest.mark.test_02_CFD_TE_932_Non_Defaults_Internal_Routes_Disabled
]
class test_02_CFD_TE_932_Non_Defaults_Internal_Routes_Disabled(SystemVxoaTemp,TestCase):
    """
    VXOA: TE-932 Consider Non-Default as Internal - doesn't work for LAN host to EC local IP flows
    author: Natasha
    Test steps:
        1. Customer intentionally configured Public IPs on the LAN interfaces - eg. <redacted-ip>
        2. Consider Non-Default route is checked.
        3. With this, any traffic to the EC’s LAN IPs should be considered as INTERNAL

        Category/group:Non-Default Subnet routes
        Feature:Routing
        CFD: VXOA-56999/TE-932
        Supported version: 9.1.x
        Note - This TC verify Non-Default subnet route disabled
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

        self.sp = ApMgmGlobals.getApplianceByIndex('a')
        # TGs
        self.tgs_name = ['a']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')

        self.lan_public_ip = (lab_credentials.get('ip_2665'))
        self.tg_public_ip = (lab_credentials.get('ip_2666'))
        self.public_subnet = (lab_credentials.get('ip_2664') + '/24')


    def test_02_CFD_TE_932_Non_Defaults_Internal_Routes_Disabled(self):
        self.data = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        self.data['nonDefaultRoutes']=False
        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, self.data)

        self.step.genStep("Get Deafult Deployment configurtaion")
        self.nepk = str(self.getApplianceID(self.sp['name']))
        app1_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk)
        self.old_app1_deployment = copy.deepcopy(app1_deployment)
        for interface in  app1_deployment['modeIfs']:
            i = 0
            if interface['ifName']=='lan0':
                app1_deployment['modeIfs'][i]['applianceIPs'][0]['ip']= self.lan_public_ip
                postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk, app1_deployment)
                break
            i=i+1
        pingAbort(self.tgs[0])
        self.tgs[0]['tgsess'].execute("ifconfig eth1 down")
        self.tgs[0]['tgsess'].execute("ifconfig eth1 %s up" % self.tg_public_ip+'/24')
        self.tgs[0]['tgsess'].execute("ip route add %s via %s" % (self.public_subnet, self.lan_public_ip))
        self.tgs[0]['tgsess'].execute("ping %s  > /dev/null &" % self.lan_public_ip)

        ret = self.verifyFlowsCount(1, ports='0', sp=self.sp,
                                        src_ip=self.tg_public_ip, dst_ip=self.lan_public_ip)
        assert_true(ret)
        act_details_flow1 = self.getFlowDetailRest(port='0', index=0, src_ip=self.tg_public_ip,dst_ip=self.lan_public_ip, sp=self.sp)

        assert_true(act_details_flow1['Internet']['Internet']['SDWAN Fabric'],'(0x604):External Subnet')



    def getApplianceID(self, appliance_name):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in appliances:
            if app['hostName'].lower() == appliance_name.lower():
                nepk = app['nePk']
        return nepk

    def tearDown(self):
        try:
            self.step.genStep('Stop flow')
            pingAbort(self.tgs[0])
            self.data=getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
            self.data['nonDefaultRoutes'] = False
            postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, self.data)
        finally:
            self.tgs[0]['tgsess'].execute("ip route del %s via %s" % (self.public_subnet, self.lan_public_ip) )
            self.tgs[0]['tgsess'].execute("ifconfig eth1 down")
            self.tgs[0]['tgsess'].execute("ifconfig eth1 %s up" % (self.tb_para['TG1_DPIP']+'/24') )
            self.step.genStep('Clear all tg information.')
            clearAllTgInfos(self.tgs)
            postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk, self.old_app1_deployment)

