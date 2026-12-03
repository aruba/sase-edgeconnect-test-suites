from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from conftest import *
import time,re
from tghelper import *
import pdb
import os
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

import logging
logger = logging.getLogger(__name__)


class SystemVxoaVRFLoopback(SystemVxoaVRFTemp):

    def init2(self):

        self.get_vrf_segment_id()

        self.default_zone = {}

        self.vrf_zone_map = applianceGetBySp(tail_url="vrfZonesMap", sp=self.sps)

        logger.info("vrf_zone_map %s", self.vrf_zone_map)

        for vrf in self.vrf_zone_map:

            logger.info("vrf %s", vrf)

            logger.info(self.vrf_zone_map[vrf])

            for id in self.vrf_zone_map[vrf]:

                self.vrf_zone_map[vrf][id]

                if self.vrf_zone_map[vrf][id]['name'] == 'Default':
                    self.default_zone[vrf] = self.vrf_zone_map[vrf]['0']['id']

                logger.info("default_zone is %s", self.default_zone)

        self.loopback_vrf_id_map = {self.loopback_names[0]: self.vrf_name_id_map['Default'],
                                    self.loopback_names[1]: self.vrf_name_id_map['Default'],
                                    self.loopback_names[2]: self.vrf_name_id_map['Red'],
                                    self.loopback_names[3]: self.vrf_name_id_map['Green'],
                                    self.loopback_names[4]: self.vrf_name_id_map['Blue'],
                                    self.loopback_names[5]: self.vrf_name_id_map['Yellow'],
                                    self.loopback_names[6]: self.vrf_name_id_map['Default'],
                                    self.loopback_names[7]: self.vrf_name_id_map['Black'],
                                    self.loopback_names[8]: self.vrf_name_id_map['Blue'],
                                    self.loopback_names[9]: self.vrf_name_id_map['Red']}

        logger.info("loopback_vrf_id_map is %s ", self.loopback_vrf_id_map)

        self.vrf_id_loopback_name = {value: key for key, value in list(self.loopback_vrf_id_map.items())}



    def init1(self):

        # ------------------------Initalizing Test Variables

        self.flow_count = 1

        self.port = '0'

        self.flow_index = 0

        self.step.genStep("Initializing Variables")

        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")

        self.loopback_names = self.drive_data['loopback_names']

        self.step.genInfo("self.loopback_names %s" % self.loopback_names)

        self.vrfs = self.drive_data['vrfs']

        self.vrf_names = self.drive_data['vrf_names']

        self.ip_addresses = self.drive_data['ip_addresses']

        self.loopback_ip_map = dict(list(zip(self.loopback_names, self.ip_addresses)))

        self.step.genInfo("loopback_ip_map %s" % self.loopback_ip_map)

        self.tga_ip = self.drive_data['tg_ip'][0]
        self.tgb_ip = self.drive_data['tg_ip'][1]
        self.ecva_lan_ip = self.drive_data['lan_ip'][0]
        self.ecvb_lan_ip = self.drive_data['lan_ip'][1]
        self.new_ip_address = self.drive_data['new_ip_address']

        self.loopback_nw = self.drive_data['loopback_nw'][0]
        self.ecvb_src_ip = self.drive_data['ecvb_src']
        self.ecvb_next_hop = self.drive_data['ecvb_next_hop'][0]

        self.base_zones = self.drive_data['zones']

    def setUp(self):

        self.step = StepGenerator(self.__class__.__doc__)

        #-----------------------Create appliance session for ECVA

        self.sps = ApMgmGlobals.getAppliance()

        self.sps_name = self.sps['name']

        self.sps_id = self.getApplianceID(self.sps_name)

        logger.info("sps name %s",self.sps_name)

        #-----------------------Create appliance session for ECVB

        self.sps_other = ApMgmGlobals.getOtherAppliance()

        self.sps_other_name = self.sps_other['name']

        self.sps_other_id = self.getApplianceID(self.sps_other_name)

        logger.info("sps name %s", self.sps_other_name)

        self.init1()

        #-----------------------Create TG session for TGA

        self.tg_names = self.drive_data['tg_names']

        self.tgs = createTgSessions(self.tg_names)

        #-----------------------Create SSH Session For ECVA

        self.spsession = ApplianceSession(self.sps)

        #------------------------Create SSH Session For ECVA

        self.spsession_other = ApplianceSession(self.sps_other)




    def SystemVxoaVRFLoopbackTemp_Setup(self):

        #------------------------Delete Existing Loopback Interfaces & VRFS if any that may stop disabling Routing Segmentation

        self.delete_loopback_interface(sp=self.sps)

        self.delete_loopback_interface(sp=self.sps_other)

        self.delete_segments()

        #------------------------Disable Routing Segmentation on Orchestrator

        self.step.genStep("Disable VRF - Routing Segmentation")

        self.enable_disable_vrf_feature(action=False)


        #-----------------------Enable Routing Segmentation on Orchestratr

        self.step.genStep("Enable VRF - Routing Segmentation")

        self.enable_disable_vrf_feature(action=True)


        #---------------------Add VRF Segment - Red,Blue,Green,Black on Orchestrator

        self.step.genStep("Add VRF Segment - Red,Blue,Green,Black")

        self.add_vrf_segment(segment_names=self.vrfs)

        time.sleep(60)

        self.get_vrf_segment_id()

        self.init2()

        #------------------------Make both Lan0 interfaces to be in DEFAULT VRF in Deployment Profile in both Devices

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps, vrf_id=self.vrf_name_id_map['Default'])

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps_other, vrf_id=self.vrf_name_id_map['Default'])

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps, vrf_id=self.vrf_name_id_map['Default'])

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps_other, vrf_id=self.vrf_name_id_map['Default'])

        # ----------------------Geting NEXT ZONE ID from Orchestrator

        next_zone_id = getGmsRestSession(tail_url="zones/nextId")

        logger.info("next_zone_id %s", next_zone_id)

        n = next_zone_id['nextId']

        logger.info("n %s", n)

        # ---------------------Framing zone ID to VRF ID Mapping

        logger.info("vrf_ids %s",self.vrf_ids)

        time.sleep(30)

        self.modify_subnet_sharing(self.sps,vrf_id_list=self.vrf_ids,lan_subnet_advertise=True,wan_subnet_advertise=True)

        self.modify_subnet_sharing(self.sps_other,vrf_id_list=self.vrf_ids,lan_subnet_advertise=True,wan_subnet_advertise=True)

        #---------------------Add Loopback Interfaces on ECVA

        self.vrf_zone_map = applianceGetBySp(tail_url="vrfZonesMap", sp=self.sps)

        logger.info("vrf_zone_map %s", self.vrf_zone_map)

        self.default_zone = {}

        for vrf in self.vrf_zone_map:

            logger.info("vrf %s" ,vrf)

            logger.info(self.vrf_zone_map[vrf])

            for id in self.vrf_zone_map[vrf]:

                self.vrf_zone_map[vrf][id]

                if self.vrf_zone_map[vrf][id]['name'] == 'Default':

                    self.default_zone[vrf] = self.vrf_zone_map[vrf]['0']['id']

                logger.info("default_zone is %s",self.default_zone)

        #----------------Create BIO
        self.createBIO_vrf()

        overlays = self.gmsrest.getOverlays()

        overlay_id = str([x for x in overlays if x['name'] == "Catchall"][0]['id'])

        self.gmsrest.addApplyOverlays(nepk=str(self.sps_id), overlayid=overlay_id)

        self.gmsrest.addApplyOverlays(nepk=str(self.sps_other_id), overlayid=overlay_id)

        self.edit_and_post_deployment_profile_wan_links_label(self.sps)

        self.edit_and_post_deployment_profile_wan_links_label(self.sps_other)


        self.add_vrf_loopback_interface(self.sps,self.loopback_names,self.vrf_ids,self.ip_addresses,self.default_zone)


        #-------------------Add Route to Loopback Network on Both TG TGA & TGB

        self.step.genStep("Adding Routes to Loopbcak Network on Both TG")

        self.tgs[0].execute("route add -net %s/16 gw %s" % (self.loopback_nw,self.ecva_lan_ip))
        self.tgs[1].execute("route add -net %s/16 gw %s" % (self.loopback_nw,self.ecvb_lan_ip))

        # -------------------------Add Loopback IP Route in Mgmt Routing Table of Remote Appliance for SelfGen Reachability

        self.step.genStep("Add Loopback IP Route in Mgmt Routing Table  of Remote Applliance for SelfGen Reachability")

        url = "networkRoutes"

        data1 = {"mgmt": [
             {"prefix": self.loopback_nw+"/24", "nexthop": self.ecvb_next_hop, "ifname": "wan0", "metric": 1, "dynamic": False,
              "active": False},
             {"prefix": self.loopback_nw+"/24", "nexthop": self.ecvb_next_hop, "nexthopId": "0", "ifname": "wan0", "metric": 1,
              "source": "0.0.0.0", "dynamic": False, "active": True}]}

        data = {"mgmt": [
            {"prefix": self.loopback_nw + "/24", "nexthop": self.tgb_ip, "ifname": "wan0", "metric": 1,
             "dynamic": False,
             "active": False},
            {"prefix": self.loopback_nw + "/24", "nexthop": self.tgb_ip, "nexthopId": "0", "ifname": "wan0",
             "metric": 1, "dynamic": False, "active": True}]}
        appliancePostBySp(sp=self.sps_other, data=data1, tail_url=url)

        time.sleep(30)


    def tearDown(self):

        try:

            self.step.genStep("Close sp sessions")

            self.spsession.close()
            self.spsession_other.close()

            self.step.genStep("Cleanup")

        except Exception as e:

            self.step.genWarning("Exception: %s" % e)


    def enable_disable_vrf_feature(self,action=True):

        # Use this function to enable Routing Segmentation on Orchestrator

        # Arguments:- action (True/False)

        # Returns :- None

        post_data = {"enable": action}

        postGmsRestSession(tail_url='vrf/config/enable', post_data=post_data)

    def get_default_zone_id(self, sp, vrf_id):

        logger.info(vrf_id)

        vrf_zone_map = applianceGetBySp(tail_url="vrfZonesMap", sp=sp)

        logger.info("vrfZonesMap %s", vrf_zone_map)

        zone_id = vrf_zone_map[str(vrf_id)]['0']['id']

        return zone_id


    def add_vrf_loopback_interface(self,sp, loopback_name_list, vrf_id_list, ip_address_list,default_zone):

        # Use this function to add loopback interface on Appliance

        # Arguments:- device,loopback_name_list,vrf_id_list,ip_address_list

        # Returns :- None

        length = len( loopback_name_list )

        post_data = {}

        logger.info("am here")

        for i in range(length):

            logger.info(str(loopback_name_list[i]))

            logger.info(str(ip_address_list[i]))

            logger.info(self.loopback_vrf_id_map[str(loopback_name_list[i])])

            vrf = self.loopback_vrf_id_map[str(loopback_name_list[i])]

            zone = default_zone[str(vrf)]

            post_data.update({str(loopback_name_list[i]):{"admin":True,"ipaddr":str(ip_address_list[i]),"nmask":32,"label":"","zone": zone,"vrf_id":self.loopback_vrf_id_map[str(loopback_name_list[i])]}})

        logger.info("post_data %s",post_data)

        appliancePostBySp(RestURL.LOOPBACK, post_data, sp)

        logger.info("Successfully Added Loopback interface %s")

        l = applianceGetBySp(RestURL.LOOPBACK,sp)

        logger.info("l is %s",l)


    def add_vrf_segment(self, segment_names):

        # Use this function to add new VRF segment in Orchestrator

        # Arguments:-segment_name

        # Returns :-None

        for segment in segment_names:

            vrf_pre_exists = self.check_vrf_segment_exists(segment_name=segment)

            if vrf_pre_exists is False:

                segments_data = {'name': str(segment)}

                postGmsRestSession(tail_url='vrf/config/segments', post_data=segments_data)

        vrfs = getGmsRestSession(tail_url='vrf/config/segments')

        logger.info("vrfs are %s",vrfs)

    def get_vrf_segment_id(self):

        vrfs = getGmsRestSession(tail_url='vrf/config/segments')

        logger.info("vrfs are %s", vrfs)

        self.vrf_id_name_map = {}

        self.vrf_name_id_map = {}

        self.vrf_ids = []

        self.vrf_names = []

        for key in vrfs:

            self.vrf_id_name_map[vrfs[key]['id']] = vrfs[key]['name']

            self.vrf_name_id_map[vrfs[key]['name']] = vrfs[key]['id']

            self.vrf_ids.append(vrfs[key]['id'])

            self.vrf_names.append(vrfs[key]['name'])

        self.vrf_name_id_map = dict(list(zip(self.vrf_names,self.vrf_ids)))

        self.vrf_id_name_map = dict(list(zip(self.vrf_ids,self.vrf_names)))

        logger.info("vrf_id_name_map %s",self.vrf_id_name_map)\

        logger.info("vrf_name_id_map %s", self.vrf_name_id_map)

        logger.info("vrf id list & name list %s %s ",self.vrf_ids,self.vrf_names)

    def delete_segments(self):

        self.get_vrf_segment_id()

        self.vrf_ids.remove(0)

        for seg in self.vrf_ids:
            tail_url = GmsRestURL.VRF_SEGMENTS + "?id=" + str(seg)
            deleteGmsRestSession(tail_url)


    def verify_vrf_loopback_interface(self,sp, loopback_name_list, exp_vrf_id_list, exp_ip_list):
        # Use this function to verify VRF Loopback interface on Appliance

        # Arguments:- device,loopback_name_list,exp_vrf_id_list,exp_ip_list

        # Returns :- None

        self.step.genStep("VERIFY IF LOOPBACK & VRF LOOPBACK is PRESENT")

        flag = 1

        length = len(loopback_name_list)

        Loopbacks = applianceGetBySp(RestURL.LOOPBACK,sp)

        logger.info("Loopbacks ^^^^^^^ %s",Loopbacks)

        for loopback in loopback_name_list:

            act_ip = Loopbacks[loopback]['ipaddr']

            act_vrf_id = Loopbacks[loopback]['vrf_id']

            exp_vrf_id = self.loopback_vrf_id_map[loopback]

            exp_ip = self.loopback_ip_map[loopback]

            logger.info("id is %s",exp_vrf_id)

            exp_vrf_name = self.vrf_id_name_map[exp_vrf_id]

            logger.info("exp_vrf_name %s",exp_vrf_name)

            if (act_ip != self.loopback_ip_map[loopback]) and (exp_vrf_id != act_vrf_id) :

                flag = 0

                logger.info("Verification Failed.act_ip %s exp_ip %s and act_vrf_id %s exp_vrf_id %s", act_ip,self.loopback_ip_map[loopback],
                        act_vrf_id, exp_vrf_id)

            else:
                logger.info("Verification Successful.act_ip %s exp_ip %s and act_vrf_id %s exp_vrf_id %s", act_ip, self.loopback_ip_map[loopback],
                        act_vrf_id, exp_vrf_id)

            flag1 = self.spsession.execute("ping -c 3 %s -seg %s" % (exp_ip,exp_vrf_name))

            #self.sendallTraffic(src)

            assert_true(flag1, "PING from ECVA to Loopback Failed")


        self.step.genInfo("PING from ECVA to Loopback Passed")

        logger.info("flag %s", flag)

        assert_true(flag, "VRF Loopback Verification Failed.")




    def check_vrf_segment_exists(self, segment_name):

        # Use this function to get vrf status (enabled/disabled)

        # Arguments:- segment_name

        # Returns :- VRF enablement status as True or False

        self.vrf_enable_tail_url = 'vrf/config/'

        segments = getGmsRestSession(tail_url='vrf/config/segments')

        logger.info("segments ^^^^^ %s",segments)

        for key in segments:

            if str(segments[key]['name']) == segment_name:
                return True

        return False

    def delete_loopback_interface(self, sp ,loopback_name_list={}):

        self.step.genStep("Delete Loopback Interface")

        logger.info("Deleteing loopback Interface %s",loopback_name_list)

        if loopback_name_list == {}:

            post_data = loopback_name_list

            appliancePostBySp(RestURL.LOOPBACK, post_data, sp)

        else:

            for loopback_name in loopback_name_list:

                self.check_loopback_exists(sp,loopback_name)

                post_data = applianceGetBySp(RestURL.LOOPBACK,sp)

                logger.info("post data %s",post_data)

                del post_data[loopback_name]

                logger.info("post data after deletion %s",post_data)

                appliancePostBySp(RestURL.LOOPBACK, post_data, sp)

                loopback_details = applianceGetBySp(RestURL.LOOPBACK, sp)

                logger.info("loopback Details %s", loopback_details)

            if loopback_name in loopback_details:

                flag = False

            else:

                flag = True

                logger.info("Loopback Interface Delete Passed")

            assert_true(flag, "Loopback Interface Delete Failed")

    def reboot_appliance(self,sp):

        post_data = {'reboot_type': 'Normal', 'save_db': True, 'clear_nm': False, 'next_partition': '',
                     'empty_db': False, 'empty_db_err': False, 'delay': 0}

        logger.info("Reboot %s", RestURL.REBOOT)

        appliancePostBySp(RestURL.REBOOT, post_data, sp)

        time.sleep(120)

        details = applianceGetBySp(RestURL.REBOOT, sp)

        logger.info('deatails %s', details)

    def check_loopback_exists(self, sp,loopback_name):

        # Use this function to get vrf status (enabled/disabled)

        # Arguments:- segment_name

        # Returns :- VRF enablement status as True or False

        Loopbacks = applianceGetBySp(RestURL.LOOPBACK, sp)

        if loopback_name in list(Loopbacks.keys()):

            loopback_details = Loopbacks[loopback_name]

            logger.info("Loopback Details: %s", loopback_details)

            flag = True
        else:
            flag = False

        return flag

    def change_vrf_loopback_ip(self,sp,loopback_name,ipaddr):

        self.check_loopback_exists(sp,loopback_name)

        self.step.genStep("Change IP address of loopback Interface")

        loopbacks_details = applianceGetBySp(RestURL.LOOPBACK, sp)

        loopbacks_details[loopback_name]['ipaddr'] = ipaddr

        post_data = loopbacks_details

        appliancePostBySp(RestURL.LOOPBACK,post_data,sp)

        loopbacks_details = applianceGetBySp(RestURL.LOOPBACK,sp)

        if (assert_equal(loopbacks_details[loopback_name]['ipaddr'],ipaddr,"Change VRF Loopback IP Address Failed")):
            pass
        else:
            logger.info("Change VRF Loopback IP Address Config Verification Passed")

        time.sleep(30)

        check = pingCheck(self.tgs[0],ipaddr)

        assert_true(check,"Change VRF Loopback IP Address PING Verification Failed, PING Failed from TGA New Loopback ip")


    def get_device_deployment_profile(self,sp):

        logger.info("GETTING DEPLOYMENT ON DEVICE %s",sp)

        deployment_file = applianceGetBySp(RestURL.DEPLOYMENT,sp)

        return deployment_file


    def edit_and_post_deployment_profile_lan0_vrf(self,sp,vrf_id):

        logger.info("GETTING DEPLOYMENT ON DEVICE %s", sp)

        data = applianceGetBySp(RestURL.DEPLOYMENT, sp)

        data['modeIfs'][0]['applianceIPs'][0]['vrf'] = vrf_id

        data['modeIfs'][0]['applianceIPs'][0]['zone'] = self.default_zone[str(vrf_id)]

        appliancePostBySp(tail_url=RestURL.DEPLOYMENT,
                         data=data, sp=sp)

    def edit_and_post_deployment_profile_wan_links_label(self,sp,label1='1',label2='2'):

        logger.info("GETTING DEPLOYMENT ON DEVICE %s", sp)

        data = applianceGetBySp(RestURL.DEPLOYMENT, sp)

        data['modeIfs'][1]['applianceIPs'][0]['label'] = label1

        data['modeIfs'][2]['applianceIPs'][0]['label'] = label2

        appliancePostBySp(tail_url=RestURL.DEPLOYMENT,
                          data=data, sp=sp)



    def verify_Reachability(self,int_ip,TG1,TG2,ECVA,ECVB,vrf1,vrf2) :

        # Verfify Reachablity from LanHost for Default VRF Loopback Interface

        self.sendallTraffic(src=self.tg_names[0],ping=True,src_type='tg',dst_type='internet',internet_ip=int_ip)

        value1 = vrf1 + ' (' + str(self.vrf_name_id_map[vrf1]) + ')'

        value2 = vrf2 + ' (' + str(self.vrf_name_id_map[vrf2]) + ')'

        self.step.genInfo("value1 %s" % value1)

        expected_flow_details = [
                                {'section' : 'General',
                                 'sub_section' : 'Segments',
                                 'flow_field' : 'Source Segment',
                                 'value' : value1
                                },
                                {'section': 'General',
                                'sub_section': 'Segments',
                                'flow_field': 'Dest Segment',
                                'value': value2
                                }
                                ]

        assert_true(self.verifyFlowDetail(src_ip=self.tga_ip,dst_ip=int_ip,expected_flow_details=
                            expected_flow_details,sp=self.sps,port =self.port,multiple_details=True))

        self.tgs[0].execute("killall -9 ping")

        # Verify Reachability From Appliance to LanHost in Default VRF

        self.spsession.execute("ping -c 25 %s -seg %s -I %s" % (self.tga_ip,vrf1,int_ip))

        assert_true(self.verifyFlowDetail(src_ip=int_ip, dst_ip=self.tga_ip, expected_flow_details=
                            expected_flow_details, sp=self.sps, port=self.port, multiple_details=True))


        #Verify Reachability From Remote Host to applaiance in Default VRF Loopback Interface

        self.sendallTraffic(src=self.tg_names[1], ping=True, src_type='tg', dst_type='internet', internet_ip=int_ip)

        assert_true(self.verifyFlowDetail(src_ip=self.tgb_ip,dst_ip=int_ip,expected_flow_details=
                            expected_flow_details,sp=self.sps,multiple_details=True,port=self.port))

        self.tgs[1].execute("killall -9 ping")

        # Verify Reachability of VRF Loopback Interface from Remote appliance

        if vrf2 == 'Default':
            src_ip = self.ecvb_src_ip[0]
        else:
            src_ip = self.ecvb_src_ip[1]

        ECVB.execute("ping -c 25 %s -seg %s" % (int_ip,vrf2))

        assert_true(self.verifyFlowDetail(src_ip=src_ip,dst_ip=int_ip,expected_flow_details=
                            expected_flow_details,sp=self.sps_other,multiple_details=True,port= self.port))

        # Verify Reachability From Appliance to Remote Host in Default VRF

        ECVA.execute("ping -c 25 %s -seg %s -I %s" % (self.tgb_ip,vrf2,int_ip))

        assert_true(self.verifyFlowDetail(src_ip=int_ip,dst_ip=self.tgb_ip,expected_flow_details=
                            expected_flow_details,multiple_details=True,sp=self.sps,port=self.port))



    def inter_vrf_DNAT_addrule(self,source_segment_id,dest_ip,dest_segment_id):

        post_data = {"20000":{"match":{"acl":"","matchstr":{"dst_ip":dest_ip}},"set":{"dst_vrf":dest_segment_id},"comment":"","enable":True,"misc":"","gms_marked":True}}

        # Add inter-Vrf routing functinality to & from Default & Red VRF
        #
        self.step.genStep("Enable Inter-Segment Routing Between VRFs")
        #
        url = "vrf/config/maps?srcSegmentId=" + str(source_segment_id)

        logger.info("url is %s", url)

        postGmsRestSession(tail_url= url,post_data=post_data)

    def add_rule_fw_zone_policy(self,source_segment_id,dest_segment_id):

        url = "vrf/config/securityPolicies/" + str(source_segment_id)+"_"+str(dest_segment_id)

        logger.info("url is %s",url)

        source_zone = self.default_zone[str(source_segment_id)]

        logger.info("source_zone is %s", source_zone)

        dest_zone = self.default_zone[str(dest_segment_id)]

        logger.info("dest_zone is %s", dest_zone)

        map = str(source_zone)+"_"+str(dest_zone)

        logger.info("map is %s",map)

        post_data = {"data":{"map1":{map:{"prio":{"20000":{"match":{"acl":""},"misc":{"rule":"enable",
                    "logging":"disable","logging_priority":0},"comment":"","gms_marked":True,"set":{"action":"allow"}},
                    "65535":{"match":{"acl":""},"misc":{"rule":"enable","logging":"disable","logging_priority":0},
                    "comment":"","gms_marked":False,"set":{"action":"deny"}}}}}},"settings":{"map1":{"imp_fw_drop":2}},
                     "options":{"merge":False,"templateApply":False}}

        logger.info("post_data is %s",post_data)

        postGmsRestSession(tail_url=url,post_data=post_data)

    def modify_subnet_sharing(self,sp,vrf_id_list,lan_subnet_advertise,wan_subnet_advertise):

        logger.info("Modify VRF Subnet Sharing")

        for vrf_id in vrf_id_list:


            logger.info("VRF_ID %s",vrf_id)

            url = "system"

            post_data = {"auto_subnet":{"vrf":{str(vrf_id):{"add_local_lan":lan_subnet_advertise,
                                                            "add_local_wan":wan_subnet_advertise,
                                                            "add_local_metric":50,"add_local_asn":False,
                                                            "local_asn_filter":False,"add_local_communities":False,
                                                            "local_communities":"",
                                                            "rtmap_to_subshare":"default_rtmap_to_subsh"}}}}

            appliancePostBySp(RestURL.SYSTEM, post_data, sp)

            url = "subnets3/configured/vrfs/"+str(vrf_id)

            post_data = {"prefix": {}}

            appliancePostBySp(url,post_data,sp)

    def flap_sp_interface(self,spsession,interface):

        self.step.genStep("Flapping SP Interface %s" % interface)

        spsession.execute("interface %s shutdown" % interface)

        spsession.execute("no interface %s shutdown" % interface)



