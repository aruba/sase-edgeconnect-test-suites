import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.Test_NextHop200,
    pytest.mark.test_13_cfd_vxoa_61174_sub_interface_flap
]
class test13CfdVxoa61174SubInterfaceFlap(systemVxoaSpirent200NextHopTemp, TestCase):
    """
        Feature: 200 next Hop
        =======

        Testcase:   TC13 :  CFD VXOA-61174 | subinterface not up after shut and followed by main interface flap
        ---------           TE-1030 | subinterface not up after shut and followed by main interface flap


        Topology:
        ---------

         -----                              --------------------
        |TG-A| ----------------------------|Appliance ECV-A DUT|
        -----                              ---------------------
        eth1.40                             lan0.40
        IP: <redacted-ip>/24                   IP: <redacted-ip>/24
                                            Next Hop: <redacted-ip>

        Steps :
        --------
        1. Create vlan Subinterface on Tga -- eth1.40
        2. Assign ip address and add route to this vlan sub interface
        3. Ceate sub interface on ecv-A (DUT) -- lan0.40
        4. Configure IP address and assign tga eth1.40 IP address as the nexthop
        5. Shut Down  subinterface lan0.40
        6. Shutdown main interface lan0
        7. Bring up Main interface lan0
        8. Verify admin  and link  status of lan0.40, it should NOT be 'up'
        9. Bring up sub interface lan0.40
        0. Verify admin  and link  status of lan0.40, it should be 'up'

        support: <redacted-ip>+
        author: Pavan
    """
    def init(self):
        self.step.genStep(" Inside Init of test 10 file ")

    def test_13_cfd_vxoa_61174_sub_interface_flap(self):

        self.tgs = createSpecificTgInfos()
        self.traffic_sess = self.tgs[0]['tgsess']
        self.step.genStep("Create sub interface %s on %s" % (self.tg_vlan[1] , self.tgs[0]['name']))
        self.traffic_sess.execute("ip link add link "+self.tg_vlan[0]+" name "+self.tg_vlan[1]+" type vlan id "+self.tg_vlan[2])
        self.traffic_sess.execute("ifconfig "+self.tg_vlan[1]+" "+self.tg_vlan_ip[0]+" netmask "+self.tg_vlan_ip[1]+" up")
        self.traffic_sess.execute("ip route add "+self.tg_vlan_ip[2]+" dev "+self.tg_vlan[1])
        time.sleep(30)
        self.step.genStep("Create vlan sub interface  %s on %s deployment page "
                          "and add %s ip %s as next hop "
                          % (self.ecv_vlan[1], self.spsessions[0].hostname, self.tg_vlan[1],self.tg_vlan_ip[0] ))
        self.configureSubInterfaceOnAppliance(interface_name=self.intf_nh[2], sp=self.sps[0],
                                              vlanIdStart=self.tg_vlan[2], ip=self.ecv_vlan[0])
        time.sleep(30)
        self.step.genStep("Ping from %s to %s" % (self.spsessions[0].hostname, self.tg_vlan_ip[0]))
        for i in range(10):
            self.step.genInfo("Loop : %s" % i)
            output = self.initiate_ping(self.spsessions[0], self.tg_vlan_ip[0])
            loss_percent = self.getPingPercent(output)
            if int(loss_percent) == 0:
                flag = True
                assert flag, "Ping Passed to tg via subinterface"
                break
            if i == 9:
                flag = False
                assert flag, "Ping Failed to via subinterface"

        self.step.genInfo("shutdown subinterface %s on %s" % (self.ecv_vlan[1], self.spsessions[0].hostname))
        self.adminDownInterface(spsession=self.spsessions[0], intf=self.ecv_vlan[1])

        self.step.genInfo("shutdown main interface %s on %s" % (self.intf_nh[2], self.spsessions[0].hostname))
        self.adminDownInterface(spsession=self.spsessions[0], intf=self.intf_nh[2])

        self.step.genInfo("Bring up main interface %s on %s" % (self.intf_nh[2], self.spsessions[0].hostname))
        self.adminDownInterface(spsession=self.spsessions[0], intf=self.intf_nh[2], down=False)

        self.step.genInfo("Check on %s for %s sub interface admin & Link status it should not be up " %(self.spsessions[0].hostname, self.ecv_vlan[1]))

        response = self.spsessions[0].execute('show interfaces '+self.ecv_vlan[1])
        exp_status = re.findall(r'Admin up:.*', response)[0].split()[2]
        assert_equal(exp_status, 'no')

        self.step.genInfo("Bring up subinterface %s on %s" % (self.ecv_vlan[1], self.spsessions[0].hostname))
        self.adminDownInterface(spsession=self.spsessions[0], intf=self.ecv_vlan[1], down=False)

    def configureSubInterfaceOnAppliance(self, interface_name=None, vlanIdStart=40,
                                           sp=None,ip=None):
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.json_data_old = copy.deepcopy(json_data)

        self.step.genInfo("configuring sub interfaces")
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                subInterface_data = {}
                subInterface_data["ip"] = ip
                subInterface_data["mask"] = 24
                subInterface_data["vlan"] = vlanIdStart
                subInterface_data["subif"] = None
                subInterface_data["wanNexthop"] = self.tg_vlan_ip[0]
                subInterface_data["wanSide"] = False if interface_name.startswith("lan") else True
                subInterface_data["lanSide"] = False if interface_name.startswith("wan") else True
                subInterface_data["dhcp"] = False
                subInterface_data["harden"]= 0
                subInterface_data["zone"] = 0
                subInterface_data["behindNAT"] = "none"
                subInterface_data["label"] = ""
                subInterface_data["maxBW"] = {}
                self.step.genInfo(subInterface_data)
                mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, sp)


    def tearDown(self):
        try:
            self.step.genStep("teardown: In TC:13 ")
            self.step.genStep("TC:13 Restore deployment page back to its original state")
            appliancePostBySp(RestURL.DEPLOYMENT, self.json_data_old, self.sps[0])
            self.step.genStep("Clear vlan sub interface %s on %s" % (self.tg_vlan[1] , self.tgs[0]['name']))
            self.traffic_sess.execute("ip link delete "+self.tg_vlan[1])
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception in teardown In TC:13:  %s" % e)
        finally:
            self.step.genStep('****** Tear Down  Complete  In TC:13!!! ******')
