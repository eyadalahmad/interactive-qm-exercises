from uuid import uuid4

import streamlit as st

from services.attempt_service import AttemptService
from services.exercise_service import ExerciseService


class ColorMixingView:
    @staticmethod
    def hex_to_rgb(hex_color: str):
        return tuple(
            int(hex_color[i:i + 2], 16)
            for i in (1, 3, 5)
        )

    @staticmethod
    def rgb_to_hex(rgb):
        return "#{:02X}{:02X}{:02X}".format(*rgb)

    def mix_colors(self, red: float, green: float, blue: float):
        rgb = tuple(
            round(value * 255 / 100)
            for value in (red, green, blue)
        )

        return self.rgb_to_hex(rgb)

    def calculate_similarity(self, target_color, mixed_color):
        target_rgb = self.hex_to_rgb(target_color)
        mixed_rgb = self.hex_to_rgb(mixed_color)

        distance = sum(
            (a - b) ** 2
            for a, b in zip(target_rgb, mixed_rgb)
        ) ** 0.5

        return max(
            0.0,
            (1 - distance / (3 * 255 ** 2) ** 0.5) * 100
        )

    def show_color_preview(self, color: str, height=45, width="40px"):
        safe_color = self.rgb_to_hex(self.hex_to_rgb(color))

        st.markdown(
            f"""
            <div style="
                background-color: {safe_color};
                height: {height}px;
                width: {width};
                border-radius: 10px;
                border: 1px solid #808080;
            "></div>
            """,
            unsafe_allow_html=True
        )

    def show_color_info(self, color: str):
        rgb = self.hex_to_rgb(color)

        st.code(color, language=None)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Rot",
                f"{rgb[0] / 255 * 100:.1f}%"
            )

        with col2:
            st.metric(
                "Grün",
                f"{rgb[1] / 255 * 100:.1f}%"
            )

        with col3:
            st.metric(
                "Blau",
                f"{rgb[2] / 255 * 100:.1f}%"
            )

    def show_attempt_result(self, attempt, rgb_help=False):
        number = attempt["attempt_number"]
        parameters = attempt["parameters"]
        results = attempt["results"]

        is_latest = (
            number == st.session_state.get("last_color_attempt")
        )

        with st.expander(
            f"Versuch {number}",
            expanded=is_latest
        ):
            col_target, col_mixed = st.columns(2)

            with col_target:
                st.markdown("### Zielfarbe")

                self.show_color_preview(
                    results["target_color"],
                    height=150,
                    width="100%"
                )

                if rgb_help:
                    self.show_color_info(
                        results["target_color"]
                    )

            with col_mixed:
                st.markdown("### Deine Farbe")

                self.show_color_preview(
                    results["mixed_color"],
                    height=150,
                    width="100%"
                )

            st.divider()

            st.markdown("### Gewählte RGB-Werte")

            if all(
                key in parameters
                for key in ("red", "green", "blue")
            ):
                red = parameters["red"]
                green = parameters["green"]
                blue = parameters["blue"]

            else:
                rgb = self.hex_to_rgb(
                    results["mixed_color"]
                )

                red, green, blue = (
                    value / 255 * 100 for value in rgb
                )

                st.caption(
                    "RGB-Werte aus der gespeicherten Mischfarbe."
                )

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("🔴 Rot", f"{red:.1f}%")

            with col2:
                st.metric("🟢 Grün", f"{green:.1f}%")

            with col3:
                st.metric("🔵 Blau", f"{blue:.1f}%")

            st.divider()

            similarity = float(
                results["similarity_percent"]
            )

            st.metric(
                "Übereinstimmung mit der Zielfarbe",
                f"{similarity:.1f}%"
            )

            st.progress(
                min(1.0, max(0.0, similarity / 100.0))
            )

    @staticmethod
    def reset_rgb_values(red_key, green_key, blue_key):
        st.session_state[red_key] = 50.0
        st.session_state[green_key] = 50.0
        st.session_state[blue_key] = 50.0

    def render(self, exercise):
        st.subheader("Farbmischung")

        if exercise is None:
            st.error("Übung nicht gefunden.")
            return

        if exercise["status"] == "locked":
            st.info(
                "Bitte warten Sie auf die Freigabe "
                "durch den Administrator."
            )
            return

        is_active = exercise["status"] == "active"

        if is_active:
            st.success("Die Übung ist aktiv.")

        elif exercise["status"] == "finished":
            st.warning("Die Übung ist abgeschlossen.")

        else:
            return

        group = st.session_state.get("student_group")

        if not group:
            st.error("Gruppe nicht gefunden.")
            return

        try:
            attempt_service = AttemptService()
            exercise_service = ExerciseService()
            current_round = exercise_service.get_current_round()

            attempts = attempt_service.get_attempts(
                group["id"],
                exercise["id"],
                current_round
            )

        except Exception:
            st.error(
                "Versuche konnten nicht geladen werden."
            )
            return

        used_attempts = len(attempts)

        remaining_attempts = max(
            0,
            attempt_service.MAX_ATTEMPTS - used_attempts
        )

        try:
            target_color = exercise_service.get_target_color()
            rgb_help = exercise_service.get_rgb_help()
        except Exception:
            st.error("Die Farbeinstellungen konnten nicht geladen werden.")
            return

        st.markdown(f"## Runde {current_round} / 2")

        st.write(
            f"**Versuche: {used_attempts} / "
            f"{attempt_service.MAX_ATTEMPTS}**"
        )

        if is_active and remaining_attempts > 0:
            session_id = attempt_service.session_service.get_current_session_id()
            attempt_scope = (group["id"], exercise["id"], session_id, current_round)
            state_key = "color_submission_state"
            state = st.session_state.get(state_key)

            if state is None or state["scope"] != attempt_scope:
                st.session_state.pop("last_color_attempt", None)
                state = {
                    "scope": attempt_scope,
                    "submission_id": str(uuid4()),
                    "awaiting_next": used_attempts > 0,
                }
                st.session_state[state_key] = state

            if state["awaiting_next"]:
                st.info(
                    "Versuch gespeichert. Starten Sie den nächsten "
                    "Versuch, um fortzufahren."
                )
                if st.button(
                    "Nächsten Versuch starten",
                    key="color_next_attempt"
                ):
                    state["submission_id"] = str(uuid4())
                    state["awaiting_next"] = False
                    st.session_state.pop("last_color_attempt", None)
                    st.rerun()
            else:
                st.markdown(f"### Versuch {used_attempts + 1}")

                col_target, col_mixed = st.columns(2)

                with col_target:
                    st.markdown("### Zielfarbe")
                    self.show_color_preview(
                        target_color,
                        height=150,
                        width="100%"
                    )

                    if rgb_help:
                        self.show_color_info(target_color)

                with col_mixed:
                    st.markdown("### Startfarbe")
                    self.show_color_preview(
                        "#808080",
                        height=150,
                        width="100%"
                    )

                st.divider()

                submission_id = state["submission_id"]

                red_key = f"color_red_{submission_id}"
                green_key = f"color_green_{submission_id}"
                blue_key = f"color_blue_{submission_id}"

                with st.form(
                    key=f"color_form_{submission_id}",
                    border=False
                ):
                    red = st.slider(
                        "🔴 Rot (R) in %",
                        min_value=0.0,
                        max_value=100.0,
                        value=50.0,
                        step=0.1,
                        format="%.1f",
                        key=red_key
                    )

                    green = st.slider(
                        "🟢 Grün (G) in %",
                        min_value=0.0,
                        max_value=100.0,
                        value=50.0,
                        step=0.1,
                        format="%.1f",
                        key=green_key
                    )

                    blue = st.slider(
                        "🔵 Blau (B) in %",
                        min_value=0.0,
                        max_value=100.0,
                        value=50.0,
                        step=0.1,
                        format="%.1f",
                        key=blue_key
                    )

                    col_confirm, col_reset = st.columns(2)

                    with col_confirm:
                        submitted = st.form_submit_button(
                            "Farbauswahl bestätigen",
                            type="primary"
                        )

                    with col_reset:
                        st.form_submit_button(
                            "Zurücksetzen",
                            on_click=self.reset_rgb_values,
                            args=(red_key, green_key, blue_key)
                        )

                if submitted and not state["awaiting_next"]:
                    mixed_color = self.mix_colors(
                        red, green, blue
                    )
                    similarity = self.calculate_similarity(
                        target_color, mixed_color
                    )

                    parameters = {
                        "red": red,
                        "green": green,
                        "blue": blue
                    }
                    results = {
                        "target_color": target_color,
                        "mixed_color": mixed_color,
                        "similarity_percent": round(similarity, 2)
                    }

                    try:
                        attempt_number = attempt_service.save_attempt(
                            group_id=group["id"],
                            exercise_id=exercise["id"],
                            parameters=parameters,
                            results=results,
                            submission_id=state["submission_id"],
                            round_number=current_round,
                        )
                        state["awaiting_next"] = True
                        st.session_state["last_color_attempt"] = attempt_number
                        st.rerun()
                    except Exception:
                        st.error(
                            "Der Versuch konnte nicht gespeichert werden."
                        )

        elif remaining_attempts == 0:
            st.success(
                "Alle Versuche wurden abgeschlossen."
            )

        last_attempt = st.session_state.get(
            "last_color_attempt"
        )

        if last_attempt is not None:
            if any(
                attempt["attempt_number"] == last_attempt
                for attempt in attempts
            ):
                st.success(
                    f"Versuch {last_attempt} von {attempt_service.MAX_ATTEMPTS} "
                    "wurde erfolgreich gespeichert."
                )

        if attempts:
            st.divider()

            st.markdown("## Gespeicherte Versuche")

            for attempt in attempts:
                self.show_attempt_result(attempt, rgb_help)