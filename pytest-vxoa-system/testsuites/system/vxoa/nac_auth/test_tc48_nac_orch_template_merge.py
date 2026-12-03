import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.test_tc48_nac_orch_template_merge
]
class TestTC48NACOrchTemplateMerge(SystemVxoaNACAuthTemp, TestCase):

    def init(self):
        pass

    def test_tc48_nac_orch_template_merge(self):
        #self.configure_dot1x_auth(self.sp1)
        self.update_deployment_profile(self.sp1, interfaces=[self.nac_interfaces[0]], label_update=True,
                                       labels=[self.all_lan_labels[0]])
        label_id = self.get_label_id(label_names=["Data"], int_type="lan")
        self.addloopback(sps=[self.sp1], interface=self.loopbackint, ip=self.loopbackip, mask=self.loopbackmask, label = label_id[0], zone="Default")
        time.sleep(60)
        data = ["nac"]
        postGmsRestSession(GmsRestURL.TEMPLATE_SELECTION_TEMPLATEGROUPS % "Default%20Template%20Group", data)

        data = {"name":"Default Template Group","comment":"",
                "templates":[{"name":"nac",
                              "valObject":{
                                  "merge": True, "nacEnable":True,
                                  "dot1x":{"1":{"name":"default","max_auth_fails":1,"max_req":0,
                                                         "eapol_logoff":False,"idrequest_period":5,
                                                         "ignore_eapolstart_after_auth":False,"quiet_period":30,
                                                         "reauth":False,"reauth_max":3,"reauth_period":86400,
                                                         "server_retry":3,"server_retry_period":60}},
                                           "macAuthProfile":{"1":{"self":1,"name":"default","max_auth_fails":1,
                                                                  "reauth":False,"reauth_period":86400,"reauth_max":3,
                                                                  "quiet_period":30,"server_retry":3,
                                                                  "server_retry_period":60},
                                                             "2":{"self":2,"name":"mac_auth_prof","max_auth_fails":1,
                                                                  "reauth":False,"reauth_period":86400,"reauth_max":3,
                                                                  "quiet_period":30,"server_retry":3,
                                                                  "server_retry_period":60}},
                                           "server":{"1":{"name":"default","address":(lab_credentials.get('ip_0001')),"key":"default","authport":1812,
                                                          "source_ip_interface":"any"},
                                                     "2":{"name":"srv1","address":(lab_credentials.get('ip_0967')),"key":"Testing123",
                                                          "authport":1812,"source_ip_interface":"Data"}},
                                           "serverGroup":{"1":{"name":"default","server":{"1":{"self":1,
                                                                                               "name":"default"}}},
                                                          "2":{"name":"srv_grp1","server":{"1":{"self":1,
                                                                                                "name":"srv1"}}}},
                                           "aaaProfile":{"1":{"self":1,"name":"default","da_enable":False,
                                                              "da_server":"","dot1x_profile":"default",
                                                              "mac_profile":"default","dot1x_default_role":"default",
                                                              "mac_default_role":"default",
                                                              "dot1x_server_group":"default",
                                                              "mac_server_group":"default"},
                                                         "2":{"self":2,"name":"aaa_prof","da_enable":False,
                                                              "da_server":"default","dot1x_profile":"default",
                                                              "mac_profile":"mac_auth_prof",
                                                              "dot1x_default_role":"default",
                                                              "mac_default_role":"default",
                                                              "dot1x_server_group":"srv_grp1",
                                                              "mac_server_group":"srv_grp1"}},
                                           "applyPolicies":{"if":{"Voice":{"self":"Voice","profile":"aaa_prof",
                                                                           "auth_type":3}}}}}]}
        postGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % "Default%20Template%20Group", data)

        data = {"templateIds": ["Default Template Group"]}
        nepk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % str(nepk1), data)
        self.step.genInfo("Going to sleep for 180 secs, waiting for templates to sync")
        time.sleep(180)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="MAC")


    def tearDown(self):
        data = {"name":"Default Template Group",
                "comment":"",
                "templates":[{"name":"nac",
                              "valObject":{"merge":True,"nacEnable":False,"dot1x":{
                                  "1":{"name":"default","max_auth_fails":1,"max_req":0,"eapol_logoff":False,
                                       "idrequest_period":5,"ignore_eapolstart_after_auth":False,"quiet_period":30,
                                       "reauth":False,"reauth_max":3,"reauth_period":86400,"server_retry":3,
                                       "server_retry_period":60}},
                                           "macAuthProfile":{"1":{"self":1,"name":"default","max_auth_fails":1,
                                                                  "reauth":False,"reauth_period":86400,"reauth_max":3,
                                                                  "quiet_period":30,"server_retry":3,
                                                                  "server_retry_period":60}},
                                           "server":{"1":{"name":"default","address":(lab_credentials.get('ip_0001')),"key":"","authport":1812,
                                                          "source_ip_interface":"any"}},
                                           "serverGroup":{"1":{"name":"default","server":{"1":{"self":1,
                                                                                               "name":"default"}}}},
                                           "aaaProfile":{"1":{"self":1,"name":"default","da_enable":False,
                                                              "da_server":"","dot1x_profile":"default",
                                                              "mac_profile":"default","dot1x_default_role":"default",
                                                              "mac_default_role":"default",
                                                              "dot1x_server_group":"default",
                                                              "mac_server_group":"default"}},
                                           "applyPolicies":{}}}]}
        postGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % "Default%20Template%20Group", data)
        data = []
        postGmsRestSession(GmsRestURL.TEMPLATE_SELECTION_TEMPLATEGROUPS % "Default%20Template%20Group", data)
        data = {"templateIds": []}
        self.nepk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % str(self.nepk1), data)
        time.sleep(120)
        self.remove_nac_config(self.sp1)
        self.abortPingTraffic(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])


