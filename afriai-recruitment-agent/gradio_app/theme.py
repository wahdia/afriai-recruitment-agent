"""Theme custom aux couleurs AfriAI Solutions."""

import gradio as gr


afriai_theme = gr.themes.Soft(
    primary_hue=gr.themes.Color(
        c50="#EEEAFE", c100="#D9D0FD", c200="#B5A1FB", c300="#8E6BF7",
        c400="#6940F0", c500="#4A1EE0", c600="#3712B8", c700="#1E0A8C",
        c800="#170775", c900="#0F045C", c950="#080130",
    ),
    secondary_hue="indigo",
    neutral_hue="slate",
    font=[gr.themes.GoogleFont("Inter"), "system-ui", "sans-serif"],
).set(
    body_background_fill="white",
    button_primary_background_fill="#1E0A8C",
    button_primary_background_fill_hover="#3712B8",
    button_primary_text_color="white",
    block_title_text_color="#1E0A8C",
    block_label_text_color="#1E0A8C",
)
