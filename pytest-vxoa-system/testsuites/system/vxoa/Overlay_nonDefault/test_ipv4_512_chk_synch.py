import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from api.common.gmsrestsession import *
from api.common.appliancerestsession import *
from api.common.vmwaretools import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from conftest import assert_equal
import pdb
import re
import pprint
import time

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.ipv4_512_chk_synch
]

class Test_512_ipv4entries_internal_subnet(TestCase):
    def setUp(self):
        '''
             Test ospf route redistribute to bgp.
        '''
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
     
        # ECV
        self.sp_name = ['ECVA', 'ECVB']
        
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
            print(" *** *** *** ")
            print(self.sps[0])
            print(" *** *** *** ")
        #pdb.set_trace()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.sp1=OSPF_SP_lib(self.spsessions[0], self.sps)
        self.sp2=OSPF_SP_lib(self.spsessions[1], self.sps)
        self.gmsrest = GmsRest()
        #self.tb = GmsTestGlobals.getTestbed().name
                     
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp1_lan0 = self.tb_params['ecva-lan0-ip']
        print("sp1_lan0 = %s" % self.sp1_lan0)
        self.sp1_lan1 = self.tb_params['ecva-lan1-ip']
        print("sp1_lan1 = %s " % self.sp1_lan1)
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        print("sp1_wan0 = %s " % self.sp1_wan0)
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']
        print("sp1_wan1 = %s " % self.sp1_wan1)
        self.vra1_g1 = self.tb_params['VR1-g1']
        print("vra1_g1 = %s " % self.vra1_g1)
        self.vra2_g1 = self.tb_params['VR2-g1']
        print("vra2_g1 = %s " % self.vra2_g1)        
        #self.vra3_g1 = self.tb_params['VRA3-g1']
        #print "vra3_g1 = %s " % self.vra3_g1
        #self.vra4_g1 = self.tb_params['VRA4-g1']
        #print "vra4_g1 = %s " % self.vra4_g1
        self.lan0, self.lan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])  
        self.lan1, self.lan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan1-ip'])        
        self.wan0, self.wan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan0-ip'])       
        self.wan1, self.wan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.sprouterid=self.lan0+'.100'
        self.vra1_g3 = self.tb_params['VR1-g2']
        print("self.vra1_g3 = %s " % self.vra1_g3)
        self.vra2_g3 = self.tb_params['VR2-g2']
        print("self.vra2_g3 = %s " % self.vra2_g3)
        self.tga1_eth1 = self.tb_params['ospfreg-tga1']
        print("self.tga1_eth1 = %s " % self.tga1_eth1)
        self.tga2_eth1 = self.tb_params['ospfreg-tga2']
        print("self.tga2_eth1 = %s " % self.tga2_eth1)

        #Config ospfreg-ecva connect with GMS
        orch_mgmt_ip = self.tb_components['orchestrator']['mgmt_addr']
        gms_json = {
                orch_mgmt_ip: {
                    "self": orch_mgmt_ip,
                    "ssl_enabled": True,
                    "keepalive_count": 1,
                    "port": 443
                }
            }
        ret = appliancePost(RestURL.GMS_REACHABILITY, gms_json)

    def test_512_ipv4entries_internal_subnet(self):
        #fh = open("/root/svn/trunk/testsuites/system/vxoa/Overlay_nonDefault/ipv4data512.txt", "r")
        fh = open(os.path.dirname(__file__)+"/ipv4data512.txt", "r")
        ar1 = []
        for line in fh:
            #self.step.genInfo(line)
            line = line.replace('\n', '')
            line = line + "/32"
            ar1.append(line)        
        #self.step.genInfo(" ======================================================== ")
        #self.step.genInfo(ar1)
        fh.close()
        
        subnet_data = {"ipv4": ar1}
        
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        #self.step.genInfo(res)
                      
        res = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        #self.step.genInfo(res)
        #self.step.genInfo(res['ipv4'])
        howmany = len(res['ipv4'])
        self.step.genInfo(howmany)
                        
        ipv4flag=0
        cnt = 0
        while cnt < 23:
            time.sleep(20)
            sp1out1=self.sp1.internal_subtable_ipv4()
            self.step.genInfo(sp1out1)
            sp1out2=self.sp1.internal_subtable_ipv6()
            self.step.genInfo(sp1out2)
                
            ar2 = sorted(ar1)
            self.step.genInfo('AFter sort ar2: %s' % ar2)
            sp1out10 = sorted(sp1out1)
            self.step.genInfo('AFter sort sp1out10: %s' % sp1out10)
        
            if sorted(ar1) == sorted(sp1out1):
                self.step.genInfo(" Appliance ipv4 internal subnet is SAME as gms ")
                ipv4flag = 1
                cnt = 25
            else: 
                self.step.genInfo(" Appliance ipv4 internal subnet is Not same as gms ")
                ipv4flag = 0
                cnt = cnt + 1
        if ipv4flag == 0:
            self.step.genInfo(" Appliance ipv4 internal subnet is not same as gms, try more than 5 minutes already. ")
            raise AssertionError(" == Appliance SP1 ipv4 internal subnet is Not same as gms CHECK from CLI OUTPUT == ")
        else:
            self.step.genInfo(" Appliance ipv4 internal subnet is same as gms. ")

        appAout1 = applianceGet(RestURL.INTERNALSUBNETS2)
        self.step.genInfo(appAout1)
        #self.step.genInfo(appAout1['ipv4'])
        appA = len(appAout1['ipv4'])
        self.step.genInfo(appA)   
        if sorted(appAout1['ipv4']) == sorted(ar1):
            self.step.genInfo(" appliance A is synchronized with gms Check from appliance RESTapi. ")
        else:
            self.step.genInfo(" appliance A is NOT synchronized with gms. ")    
            raise AssertionError(" == Appliance SP1 ipv4 internal subnet is Not same as gms CHECK from appliance RESTapi== ")
            '''
            time.sleep(30)
            appAout1 = applianceGet(RestURL.INTERNALSUBNETS2)
            # self.step.genInfo(appAout1)
            # self.step.genInfo(appAout1['ipv4'])
            appA = len(appAout1['ipv4'])
            self.step.genInfo(appA)
            if sorted(appAout1['ipv4']) == sorted(ar1):
                self.step.genInfo(" appliance A is synchronized with gms Check from appliance RESTapi. ")
            else:
                self.step.genInfo(" appliance A is NOT synchronized with gms. ")
                asserts(" == Appliance SP1 ipv4 internal subnet is Not same as gms CHECK from appliance RESTapi== ")
            '''

        time.sleep(30)
        appBout1 = applianceGet(RestURL.INTERNALSUBNETS2, other_app = 'yes')
        # self.step.genInfo(appBout1)
        #self.step.genInfo(appBout1['ipv4'])
        appB = len(appBout1['ipv4'])
        self.step.genInfo(appB)
        if sorted(appBout1['ipv4']) == sorted(ar1):
            self.step.genInfo(" appliance B is synchronized with gms Check from appliance RESTapi. ")
        else:
            self.step.genInfo(" appliance B is NOT synchronized with gms. ")   
            raise AssertionError(" == Appliance SP2 ipv4 internal subnet is Not same as gms CHECK from appliance RESTapi == ")
            '''
            time.sleep(30)
            appBout1 = applianceGet(RestURL.INTERNALSUBNETS2, other_app='yes')
            appB = len(appBout1['ipv4'])
            self.step.genInfo(appB)
            #self.step.genInfo(appBout1['ipv4'])
            if sorted(appBout1['ipv4']) == sorted(ar1):
                self.step.genInfo(" appliance B is synchronized with gms Check from appliance RESTapi. ")
            else:
                self.step.genInfo(" appliance B is NOT synchronized with gms. ")
                asserts(" == Appliance SP2 ipv4 internal subnet is Not same as gms CHECK from appliance RESTapi == ")
            '''

    def tearDown(self):
        """
        Internal IPv4 subnets:
        -----------------
        <redacted-ip>/8
        #<redacted-ip>/12
        <redacted-ip>/16
        #<redacted-ip>/16
        """
        subnet_data = {
                          "ipv4": [
                            (lab_credentials.get('ip_0449') + "/8"),
                            (lab_credentials.get('ip_3021') + "/16"),
                            (lab_credentials.get('ip_2905') + "/12"),
                            (lab_credentials.get('ip_2851') + "/16"),

                          ],
                          "ipv6": [
                            (lab_credentials.get('ip6_0836') + "/16")
                          ],
                          "nonDefaultRoutes": "false"
                      }
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data) 
        self.spsessions[0].close()  
        self.spsessions[1].close()
