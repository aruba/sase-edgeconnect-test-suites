import os
import logging
import random
from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.utils import getImages

class Upgrade(ApplianceMgmt):
    def __init__(self):
        super(Upgrade, self).__init__(["Maintenance", "Software Upgrade"])
        self.el = self.be.el['vxoa_maintenance_upgrade']
    
    def get_image(self, remote_host, username, passwd, image_version=None, excluded_ver=None, req_scp=False):
        if image_version is None:
            if "VXOA_BRANCH" in os.environ:
                image_version = os.environ["VXOA_BRANCH"]
            else:
                image_version = "0.0.0.0";
        target_imgs = getImages(branch=image_version, num=3)
        target_img = random.choice([x for x in target_imgs if excluded_ver not in x])
        target_file = 'image-%s.img' % target_img
        if req_scp:
            os.system("wget http://hq-img-srv/builds/latest/{0} -O {0}".format(target_file))
        return target_file
