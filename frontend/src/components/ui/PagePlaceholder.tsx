/**
 * Placeholder page used until feature modules are implemented.
 */

import './PagePlaceholder.css'

type PagePlaceholderProps = {
  title: string
  description: string
}

/**
 * Renders a titled placeholder for an unfinished route.
 */
export function PagePlaceholder({ title, description }: PagePlaceholderProps) {
  return (
    <section className="page-placeholder">
      <h1>{title}</h1>
      <p>{description}</p>
    </section>
  )
}
