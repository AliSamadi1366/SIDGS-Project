"""GroupCGenerator of Image Generation. See SDS 5.2.5.

OWNER: Seher Gurel Mousselli
"""
from app.image_generation.group_b_generator import GroupBGenerator


class GroupCGenerator(GroupBGenerator):
    """Group C: like Group B, then one review-and-improve cycle and a second image."""

    group = "C"

    def after_first_image(self, prompt: str, image: bytes, record_id: int) -> int:
        """Review the first image, improve the prompt once and create the second image.

        The first image is kept (revision 0). Returns the record ID of the second image.
        """
        # TODO (Seher):
        #   1. feedback = self._review_image(image, prompt)
        #   2. better_prompt = self._improve_prompt(feedback)
        #   3. second_image = self._ai_service.create_image(better_prompt)
        #   4. return self._save(better_prompt, second_image, feedback=feedback,
        #                        source_record=record_id, revision_number=1)
        raise NotImplementedError("Group C is not written yet (Seher).")

    def _review_image(self, image: bytes, prompt: str) -> str:
        """Ask the multimodal model what does not match the prompt."""
        return self._ai_service.review_image(image, prompt)

    def _improve_prompt(self, feedback: str) -> str:
        """Improve the prompt once with the feedback."""
        return self._ai_service.write_prompt(self._event, self._event.context, feedback)
