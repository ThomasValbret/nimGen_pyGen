"""A projected attachment learning rate must change actual relational learning."""
import unittest

from worldfit.game_core import create_world
from worldfit.game_links import project_all


class AttachmentRateContract(unittest.TestCase):
    def test_attachment_plasticity_changes_social_learning(self):
        outcomes = []
        for rate in (0, 1000):
            world = create_world(seed="attachment-rate", population=2)
            actor, target = sorted(world.persons)
            person = world.persons[actor]
            person["traits"]["attachment_plasticity"] = rate
            person["mind"]["stress"] = 0
            before = person["relations"][target]["attachment"]
            projected = project_all(world, actor)["individu.plasticite_attachement[objet]"][target]
            self.assertEqual(projected, str(rate // 1000))
            world._finish_action(actor, "socialize", target)
            outcomes.append(person["relations"][target]["attachment"] - before)
        self.assertEqual(outcomes[0], 0)
        self.assertGreater(outcomes[1], 0)


if __name__ == "__main__":
    unittest.main()
